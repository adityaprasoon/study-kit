param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Pdf', 'Pptx', 'Docx', 'Vtt', 'ContactSheet', 'OcrFiles')]
    [string]$Mode,
    [Parameter(Mandatory = $true)][string]$Path,
    [Parameter(Mandatory = $true)][string]$OutputDirectory,
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]*$')][string]$SourceId,
    [ValidateRange(1, 2147483647)][int]$FirstPage = 1,
    [ValidateRange(0, 2147483647)][int]$LastPage = 0,
    [switch]$RenderOnly,
    [switch]$RemoveAnnotations
)

$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'This helper is Windows-only.' }
if ($PSVersionTable.PSEdition -ne 'Desktop' -or $PSVersionTable.PSVersion.Major -ne 5) {
    throw 'Run this helper in Windows PowerShell 5.1; other runtimes have not been verified.'
}
if ($RemoveAnnotations -and $Mode -ne 'Pptx') { throw 'RemoveAnnotations is supported only in Pptx mode.' }
$source = Get-Item -LiteralPath $Path
$sourceDirectory = if ($source.PSIsContainer) { $source.FullName } else { $source.DirectoryName }
$destination = [System.IO.Path]::GetFullPath((Join-Path $OutputDirectory $SourceId))
if ($destination.Equals($sourceDirectory, [System.StringComparison]::OrdinalIgnoreCase) -or
    $destination.StartsWith($sourceDirectory.TrimEnd('\') + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Keep extraction output outside the source directory.'
}
if (Test-Path -LiteralPath $destination) { throw ('Refusing to overwrite an existing output: ' + $destination) }
$null = New-Item -ItemType Directory -Path $destination
$utf8 = New-Object System.Text.UTF8Encoding($false)
$records = New-Object 'System.Collections.Generic.List[object]'
$textLines = New-Object 'System.Collections.Generic.List[string]'

function Save-Json([string]$Name, $Value) {
    [System.IO.File]::WriteAllText((Join-Path $destination $Name), (ConvertTo-Json -InputObject $Value -Depth 10) + "`n", $utf8)
}

function Read-ZipXml($Archive, [string]$EntryName) {
    $entry = $Archive.GetEntry($EntryName)
    if (-not $entry) { throw ('Missing archive entry: ' + $EntryName) }
    $reader = New-Object System.IO.StreamReader($entry.Open())
    try { return [xml]$reader.ReadToEnd() } finally { $reader.Dispose() }
}

if ($Mode -in 'Pdf', 'OcrFiles') {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
    $null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
    $null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime]
    $null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
    $null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
    $taskMethods = [System.WindowsRuntimeSystemExtensions].GetMethods()
    $operationMethod = $taskMethods | Where-Object {
        $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
    } | Select-Object -First 1
    $actionMethod = $taskMethods | Where-Object {
        $_.Name -eq 'AsTask' -and -not $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'
    } | Select-Object -First 1

    function Wait-Operation($Operation, [Type]$ResultType) {
        $task = $operationMethod.MakeGenericMethod($ResultType).Invoke($null, @($Operation))
        $task.Wait()
        return ,$task.Result
    }

    function Wait-Action($Action) {
        $task = $actionMethod.Invoke($null, @($Action))
        $task.Wait()
    }

    function Read-OcrStream($Stream) {
        $Stream.Seek(0)
        $decoder = Wait-Operation ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($Stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Wait-Operation ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        try {
            $result = Wait-Operation ($ocr.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
            return (@($result.Lines | ForEach-Object { $_.Text }) -join "`n")
        } finally { $bitmap.Dispose() }
    }

    $ocr = if (-not $RenderOnly) { [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
    if (-not $RenderOnly -and -not $ocr) { throw 'No existing OCR language. For PDF rendering only, use -RenderOnly with a fresh SourceId.' }
}

switch ($Mode) {
    'Pdf' {
        $file = Wait-Operation ([Windows.Storage.StorageFile]::GetFileFromPathAsync($source.FullName)) ([Windows.Storage.StorageFile])
        $pdf = Wait-Operation ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
        $totalPages = [int]$pdf.PageCount
        if ($LastPage -eq 0) { $LastPage = $totalPages }
        if ($FirstPage -gt $LastPage -or $LastPage -gt $totalPages) { throw ('Invalid PDF range; total pages: ' + $totalPages) }
        foreach ($pageNumber in $FirstPage..$LastPage) {
            $page = $pdf.GetPage([uint32]($pageNumber - 1))
            $stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
            try {
                $options = New-Object Windows.Data.Pdf.PdfPageRenderOptions
                $options.DestinationWidth = [uint32][math]::Min(1800, [math]::Floor(2400 * $page.Size.Width / $page.Size.Height))
                Wait-Action ($page.RenderToStreamAsync($stream, $options))
                $stream.Seek(0)
                $imageName = '{0}-page-{1:D3}.png' -f $SourceId, $pageNumber
                $output = [System.IO.File]::Open((Join-Path $destination $imageName), 'CreateNew', 'Write')
                try { [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream).CopyTo($output) } finally { $output.Dispose() }
                $text = if ($RenderOnly) { '' } else { Read-OcrStream $stream }
                $records.Add([pscustomobject]@{page = $pageNumber; image = $imageName; text = $text; render_only = [bool]$RenderOnly})
                $textLines.Add('SOURCE ' + $SourceId + ' PDF PAGE ' + $pageNumber)
                $textLines.Add($text)
                $textLines.Add('')
            } finally { $stream.Dispose(); $page.Dispose() }
        }
        Save-Json ($SourceId + '-pages.json') ([pscustomobject]@{total_pages = $totalPages; pages = $records.ToArray()})
    }
    'Pptx' {
        function Read-ShapeText($Shapes) {
            foreach ($shape in $Shapes) {
                if ($shape.HasTextFrame -and $shape.TextFrame.HasText) { $shape.TextFrame.TextRange.Text }
                if ($shape.HasTable) {
                    foreach ($row in 1..$shape.Table.Rows.Count) {
                        $cells = foreach ($column in 1..$shape.Table.Columns.Count) { $shape.Table.Cell($row, $column).Shape.TextFrame.TextRange.Text }
                        $cells -join ' | '
                    }
                }
                if ($shape.Type -eq 6) { Read-ShapeText $shape.GroupItems }
            }
        }
        function Remove-InkShapes($Shapes) {
            $removed = 0
            for ($shapeIndex = $Shapes.Count; $shapeIndex -ge 1; $shapeIndex--) {
                $shape = $Shapes.Item($shapeIndex)
                if ($shape.Type -in 22, 23) {
                    $shape.Delete()
                    $removed++
                } elseif ($shape.Type -eq 6) {
                    $removed += (Remove-InkShapes $shape.GroupItems)
                }
            }
            return $removed
        }
        $powerPoint = New-Object -ComObject PowerPoint.Application
        $presentation = $null
        $startedWithNoPresentations = $false
        try {
            $startedWithNoPresentations = $powerPoint.Presentations.Count -eq 0
            if (-not $startedWithNoPresentations) { throw 'PowerPoint already has open presentations; leave that session untouched and retry after the user closes it.' }
            $powerPoint.DisplayAlerts = 1
            $presentation = $powerPoint.Presentations.Open($source.FullName, -1, 0, 0)
            $height = [int](1600 * $presentation.PageSetup.SlideHeight / $presentation.PageSetup.SlideWidth)
            foreach ($slide in $presentation.Slides) {
                $removedAnnotations = 0
                if ($RemoveAnnotations) {
                    $removedAnnotations = Remove-InkShapes $slide.Shapes
                    for ($commentIndex = $slide.Comments.Count; $commentIndex -ge 1; $commentIndex--) {
                        $slide.Comments.Item($commentIndex).Delete()
                        $removedAnnotations++
                    }
                }
                $imageName = '{0}-slide-{1:D3}.png' -f $SourceId, $slide.SlideIndex
                $slide.Export((Join-Path $destination $imageName), 'PNG', 1600, $height)
                $text = @(Read-ShapeText $slide.Shapes) -join "`n"
                $records.Add([pscustomobject]@{slide = $slide.SlideIndex; hidden = [bool]$slide.SlideShowTransition.Hidden; image = $imageName; text = $text; annotation_objects_removed = $removedAnnotations})
                $textLines.Add('SOURCE ' + $SourceId + ' ORIGINAL SLIDE ' + $slide.SlideIndex)
                $textLines.Add($text)
                $textLines.Add('')
            }
            Save-Json ($SourceId + '-slides.json') ([pscustomobject]@{total_slides = $presentation.Slides.Count; remove_annotations = [bool]$RemoveAnnotations; slides = $records.ToArray()})
        } finally {
            try {
                if ($presentation) {
                    if ($RemoveAnnotations) { $presentation.Saved = -1 }
                    $presentation.Close()
                }
            } finally {
                if ($startedWithNoPresentations -and $powerPoint.Presentations.Count -eq 0) { $powerPoint.Quit() }
                $null = [System.Runtime.InteropServices.Marshal]::ReleaseComObject($powerPoint)
            }
        }
    }
    'Docx' {
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive = [System.IO.Compression.ZipFile]::OpenRead($source.FullName)
        $imagesDirectory = Join-Path $destination 'images'
        $null = New-Item -ItemType Directory -Path $imagesDirectory
        try {
            $document = Read-ZipXml $archive 'word/document.xml'
            $relationships = Read-ZipXml $archive 'word/_rels/document.xml.rels'
            $targets = @{}
            foreach ($relationship in $relationships.DocumentElement.ChildNodes) { $targets[$relationship.Id] = $relationship }
            $manager = New-Object System.Xml.XmlNamespaceManager($document.NameTable)
            $manager.AddNamespace('w', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main')
            $manager.AddNamespace('a', 'http://schemas.openxmlformats.org/drawingml/2006/main')
            $manager.AddNamespace('m', 'http://schemas.openxmlformats.org/officeDocument/2006/math')
            $paragraphNumber = 0
            foreach ($paragraph in $document.SelectNodes('//w:p', $manager)) {
                $paragraphNumber++
                $text = ($paragraph.SelectNodes('.//w:t | .//m:t', $manager) | ForEach-Object { $_.InnerText }) -join ''
                $images = New-Object 'System.Collections.Generic.List[object]'
                foreach ($image in $paragraph.SelectNodes('.//a:blip', $manager)) {
                    $relationshipId = $image.GetAttribute('embed', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
                    if (-not $relationshipId) { $relationshipId = $image.GetAttribute('link', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships') }
                    $relationship = $targets[$relationshipId]
                    if (-not $relationship) { throw ('Unresolved DOCX image relationship: ' + $relationshipId) }
                    if ($relationship.TargetMode -eq 'External') {
                        $images.Add([pscustomobject]@{relationship = $relationshipId; external = $true; extracted = $false})
                        continue
                    }
                    $target = [System.Uri]::new([System.Uri]'http://package/word/document.xml', [string]$relationship.Target).AbsolutePath.TrimStart('/')
                    $entry = $archive.GetEntry([System.Uri]::UnescapeDataString($target))
                    if (-not $entry) { throw ('Missing embedded image: ' + $target) }
                    $imageName = $relationshipId + '-' + [System.IO.Path]::GetFileName($target)
                    $outputPath = Join-Path $imagesDirectory $imageName
                    if (-not (Test-Path -LiteralPath $outputPath)) { [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $outputPath) }
                    $images.Add([pscustomobject]@{relationship = $relationshipId; external = $false; extracted = $true; image = 'images/' + $imageName})
                    $textLines.Add('IMAGE PARAGRAPH ' + $paragraphNumber + ': images/' + $imageName)
                }
                $records.Add([pscustomobject]@{paragraph = $paragraphNumber; text = $text; images = $images.ToArray()})
                if ($text.Trim()) { $textLines.Add('PARAGRAPH ' + $paragraphNumber + ': ' + $text) }
            }
            Save-Json ($SourceId + '-paragraphs.json') ($records.ToArray())
        } finally { $archive.Dispose() }
    }
    'Vtt' {
        $content = [System.IO.File]::ReadAllText($source.FullName)
        $cueNumber = 0
        foreach ($block in ($content -split '\r?\n\s*\r?\n')) {
            if (-not $block.Trim() -or $block.TrimStart() -match '^(WEBVTT|NOTE|STYLE|REGION)(\s|$)') { continue }
            $match = [regex]::Match($block, '(?m)^(?<start>(?:\d{2,}:)?\d{2}:\d{2}\.\d{3}) --> (?<end>(?:\d{2,}:)?\d{2}:\d{2}\.\d{3})[^\r\n]*\r?\n(?<body>[\s\S]+)$')
            if (-not $match.Success) { throw 'Unmatched VTT block: inspect the original rather than silently dropping dialogue.' }
            $cueNumber++
            $cueId = $block.Substring(0, $match.Index).Trim()
            $body = $match.Groups['body'].Value
            $speakers = @([regex]::Matches($body, '<v\s+([^>]+)>') | ForEach-Object { [System.Net.WebUtility]::HtmlDecode($_.Groups[1].Value.Trim()) } | Select-Object -Unique)
            $text = [System.Net.WebUtility]::HtmlDecode(([regex]::Replace($body, '<[^>]+>', '') -replace '\s+', ' ').Trim())
            $records.Add([pscustomobject]@{cue = $cueNumber; cue_id = $cueId; start = $match.Groups['start'].Value; end = $match.Groups['end'].Value; speakers = $speakers; text = $text})
            $textLines.Add('SOURCE ' + $SourceId + ' CUE ' + $cueNumber + ' ID ' + $cueId + ' ' + $match.Groups['start'].Value + ' --> ' + $match.Groups['end'].Value + ' SPEAKERS ' + ($speakers -join ', '))
            $textLines.Add($text)
            $textLines.Add('')
        }
        if ($records.Count -eq 0) { throw 'No VTT cues extracted; inspect the source format.' }
        Save-Json ($SourceId + '-cues.json') ($records.ToArray())
    }
    'ContactSheet' {
        Add-Type -AssemblyName System.Drawing
        $images = @(Get-ChildItem -LiteralPath $source.FullName -Filter '*.png' -File | Where-Object { $_.BaseName -notlike '*-contact-*' } | Sort-Object Name)
        if ($images.Count -eq 0) { throw 'No source PNG images found.' }
        $font = New-Object System.Drawing.Font('Arial', 15)
        try {
            for ($offset = 0; $offset -lt $images.Count; $offset += 9) {
                $canvas = New-Object System.Drawing.Bitmap(1920, 1260)
                $graphics = [System.Drawing.Graphics]::FromImage($canvas)
                try {
                    $graphics.Clear([System.Drawing.Color]::White)
                    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
                    for ($position = 0; $position -lt 9 -and ($offset + $position) -lt $images.Count; $position++) {
                        $imageFile = $images[$offset + $position]
                        $image = [System.Drawing.Image]::FromFile($imageFile.FullName)
                        try {
                            $left = ($position % 3) * 640
                            $top = [int][math]::Floor($position / 3) * 420
                            $scale = [math]::Min(630 / $image.Width, 380 / $image.Height)
                            $graphics.DrawImage($image, $left, ($top + 30), [int]($image.Width * $scale), [int]($image.Height * $scale))
                            $graphics.DrawString($imageFile.BaseName, $font, [System.Drawing.Brushes]::Black, $left, $top)
                        } finally { $image.Dispose() }
                    }
                    $imageName = '{0}-contact-{1:D3}-{2:D3}.png' -f $SourceId, ($offset + 1), ([math]::Min($offset + 9, $images.Count))
                    $canvas.Save((Join-Path $destination $imageName), [System.Drawing.Imaging.ImageFormat]::Png)
                    $records.Add([pscustomobject]@{image = $imageName; inputs = @($images[$offset..([math]::Min($offset + 8, $images.Count - 1))].Name)})
                } finally { $graphics.Dispose(); $canvas.Dispose() }
            }
        } finally { $font.Dispose() }
        Save-Json ($SourceId + '-contacts.json') ($records.ToArray())
    }
    'OcrFiles' {
        if ($RenderOnly) { throw '-RenderOnly applies to PDF extraction, not image OCR.' }
        Add-Type -AssemblyName System.Drawing
        $files = if ($source.PSIsContainer) { @(Get-ChildItem -LiteralPath $source.FullName -File) } else { @($source) }
        foreach ($imageFile in ($files | Sort-Object Name)) {
            if ($imageFile.Extension.ToLowerInvariant() -notin '.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff') {
                $records.Add([pscustomobject]@{image = $imageFile.Name; status = 'not-ocr-screened-format'; text = ''})
                continue
            }
            $imagePath = $imageFile.FullName
            $drawing = [System.Drawing.Image]::FromFile($imagePath)
            try {
                if ([math]::Max($drawing.Width, $drawing.Height) -gt 2400) {
                    $scale = 2400 / [math]::Max($drawing.Width, $drawing.Height)
                    $small = New-Object System.Drawing.Bitmap([int]($drawing.Width * $scale), [int]($drawing.Height * $scale))
                    $graphics = [System.Drawing.Graphics]::FromImage($small)
                    try {
                        $graphics.DrawImage($drawing, 0, 0, $small.Width, $small.Height)
                        $imagePath = Join-Path $destination ($imageFile.Name + '-ocr-resized.png')
                        $small.Save($imagePath, [System.Drawing.Imaging.ImageFormat]::Png)
                    } finally { $graphics.Dispose(); $small.Dispose() }
                }
            } finally { $drawing.Dispose() }
            $storageFile = Wait-Operation ([Windows.Storage.StorageFile]::GetFileFromPathAsync($imagePath)) ([Windows.Storage.StorageFile])
            $stream = Wait-Operation ($storageFile.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
            try { $text = Read-OcrStream $stream } finally { $stream.Dispose() }
            $records.Add([pscustomobject]@{image = $imageFile.Name; status = 'ocr-screened'; text = $text})
            $textLines.Add('IMAGE ' + $imageFile.Name)
            $textLines.Add($text)
            $textLines.Add('')
        }
        Save-Json ($SourceId + '-images-ocr.json') ($records.ToArray())
    }
}

[System.IO.File]::WriteAllLines((Join-Path $destination ($SourceId + '-full.txt')), $textLines.ToArray(), $utf8)
if (-not $source.PSIsContainer) {
    Save-Json ($SourceId + '-source.json') ([pscustomobject]@{
        source_id = $SourceId; original_path = $source.FullName; mode = $Mode
        bytes = $source.Length; modified_utc = $source.LastWriteTimeUtc.ToString('o')
        sha256 = (Get-FileHash -LiteralPath $source.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    })
}
[pscustomobject]@{mode = $Mode; source_id = $SourceId; records = $records.Count; output = $destination}
