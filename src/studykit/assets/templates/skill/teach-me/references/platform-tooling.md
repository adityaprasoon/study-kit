# Platform-Specific Source Tooling

Shared extraction guidance for **Course Prep** and **Teach Me**. Read the common safeguards and the section for the current host before discovering tools or extracting source materials. Other operating-system sections are reference only; do not run their commands on the current host.

This document governs tooling, not source approval, course scope, teaching order, quizzes, readiness, or when notes may be written. Follow the invoking agent's rules for those decisions.

## Common Safeguards

- Probe installed capabilities in the current session. Historical successes and installation paths below are not proof of present availability. Do not install tools, change environment variables or execution policy, edit the registry, add OCR languages, or request elevation to make extraction work.
- Use only approved local materials and approved web pages. A reference URL inside a document is not permission to fetch it. Browser interaction with approved live material must inspect its actual controls/state; opening a local PDF does not establish that its content was readable.
- Prefer `rg --files` for discovery and `rg -n -i -C 5` for searching extracted text when available. Use editor discovery/search otherwise. Never search binary PDF/PPTX files as though that extracts their contents. Read surrounding passages, not only matches.
- Keep conversions and extracts in a new session-specific temporary directory, outside the source folders. Preserve originals and refuse to overwrite existing outputs. Use exact input patterns/source IDs so generated indexes cannot be reingested as original sources.
- Prefer native PDF text with `pdftotext -layout` when installed. For example, `pdftotext -f 10 -l 15 -layout "source.pdf" -` selects PDF positions 10-15, not printed page labels. Resolve printed-page offsets from the contents or rendered pages and record both where useful.
- Inspect slide text and substantive visuals. Text extraction, OCR, a successful conversion command, or a contact-sheet thumbnail alone does not prove complete coverage. Inspect full-resolution dense diagrams/equations, labels, units, scales, arrows, tables, and annotations. Verify exported counts and original slide positions, including hidden slides.
- Inspect DOCX relationships and embedded question images as well as paragraph text. Keep paragraph positions and adjacent exam headings with images. OCR-screening helps locate relevant material, but empty OCR is not proof that an image is blank. Record unsupported formats, external relationships, or unreadable math rather than fetching or guessing.
- Preserve VTT cue IDs and speaker attribution in readable extracts; keep the original authoritative. Search all provided transcripts by concepts, including closing Q&A after transitions to another or excluded topic. Relevant discussion can return to earlier material.
- Copy only needed durable visuals into the course pack or the running-notes attachment location, as appropriate to the invoking agent. Never link durable material to temporary extracts. Preparing assets does not authorize early notes: Teach Me still follows teach, clarify, quiz discussion, then notes.
- Before reporting a missing capability, consult [the tooling observations](../suggestions/teach-me-agent.md) and try applicable guidance. For a concrete current limitation, append a dated capability/state/impact/workaround/resolution entry there under the invoking agent's rules. Do not overwrite history or log merely optional tools.

## Annotation-Free Durable Visuals

- Inspect the annotated source before cleaning it. Notes and course-pack images must omit lecturer-added ink, freehand highlights, and comments; retain any substantive teaching content in the explanation or a faithful clean redraw. Annotated originals may still be used during live teaching.
- Clean a temporary or unsaved working copy only. Never save changes to the original deck. Remove only positively identified annotation objects or layers; do not delete ordinary lines, arrows, freeform shapes, text, or highlights merely because of their colour or appearance. Do not paint over annotations or guess the content underneath.
- On Windows, use the helper's `Pptx` mode with `-RemoveAnnotations` and a fresh source ID. It removes Office ink and ink-comment shapes (types 22 and 23), including those inside groups, and slide comments from an unsaved read-only presentation. The default export retains annotations for source inspection. The clean JSON records the requested mode and per-slide removed-object counts; these counts do not prove that no flattened annotations remain.
- On other hosts, use a verified editor or structured PPTX-editing workflow on a temporary copy to remove identifiable annotation objects before rendering. Rendering or converting a deck alone does not establish that its annotations were removed. Flattened marks inside raster images, PDFs, or ordinary slide shapes may not be separable safely: report the limitation and use a verified clean source or faithful redraw, or request an unannotated original. Never label an unverified export clean.
- Compare the exported slide count, original positions, hidden states, text, and diagram content with the source, visually inspect each durable image, and verify that the original file hash is unchanged. Check that the actual image linked from the notes or pack is the clean version.

## macOS and Linux

Use the command-first workflow when these tools are installed:

```sh
command -v rg pdftotext pdfinfo pdftoppm soffice
```

On macOS, if a command is absent from `PATH`, check its existing executable under `/opt/homebrew/bin/`; an existing Intel Homebrew installation may instead use `/usr/local/bin/`. Do not assume either exists, install Homebrew, or modify `PATH`. Do not apply Homebrew paths to Linux. Use editor search and the remaining verified tools when a command is unavailable.

Create an isolated temporary directory using the shell's available temporary-directory facility, such as `mktemp -d`. With installed Poppler, inspect PDF counts using `pdfinfo` and render needed positions using `pdftoppm`, for example:

```sh
pdfinfo "source.pdf"
pdftotext -f 10 -l 15 -layout "source.pdf" -
pdftoppm -f 10 -l 15 -scale-to 1800 -png "source.pdf" "$session/pages"
```

Here `$session` is the new temporary directory. If `soffice` is available, export PPTX there and inspect the resulting PDF:

```sh
soffice --headless --convert-to 'pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"true"}}' --outdir "$session" "slides.pptx"
```

The hidden-slide export option resolved an observed macOS run where 78 original slides otherwise became 73 PDF pages. It is not proof that a different installed version preserves every slide or layout; verify the count against the original deck and check clipping/fonts. If conversion is unavailable or unreliable, inspect PPTX XML, relationships, and embedded images, combining text with layout rather than inventing missing content. Do not assume a macOS-specific image utility exists on Linux.

## Windows

### Probe Before Choosing a Fallback

The first Windows run on 2026-11-16 had Python/Node and installed desktop Office, but no `rg`, Poppler commands, LibreOffice, or PDF packages in the active Python environment. These are installation differences, not permanent Windows limitations.

```powershell
Get-Command rg,pdftotext,pdfinfo,pdftoppm,soffice,python,node -ErrorAction SilentlyContinue
Test-Path 'Registry::HKEY_CLASSES_ROOT\PowerPoint.Application\CLSID'
$PSVersionTable
```

Prefer existing native text tools when present. Without `rg`, use editor tools or PowerShell:

```powershell
Get-ChildItem -LiteralPath 'approved-folder' -Recurse -File
Select-String -LiteralPath 'extracted.txt' -Pattern 'topic' -Context 5,5
```

The original machine's Office executable was under `C:\Program Files\Microsoft Office\root\Office16\`, but do not hard-code that installation path or assume Office is installed. Registry probing does not launch Office.

### Reusable Extraction Helper

Read and use [the Windows extraction helper](../scripts/course-prep-windows.ps1). Despite its historical name, the same helper serves both agents. It has no course paths, package installation, teaching behavior, or pack/note-writing logic. Its modes are `Pdf`, `Pptx`, `Docx`, `Vtt`, `ContactSheet`, and `OcrFiles`.

Use **Windows PowerShell 5.1** for this helper and the verified WinRT fallback, not an unverified PowerShell 7 or Python environment. If another shell is active, locate `powershell.exe` and invoke it explicitly only when a separate Windows PowerShell process is needed. If policy blocks execution, report the blocker; do not bypass it or change the execution policy.

From the workspace root, replace the example paths with approved sources and select only the modes needed:

```powershell
$session = Join-Path $env:TEMP ('course-prep-' + [guid]::NewGuid().ToString('N'))
$helper = '<skill-dir>\scripts\course-prep-windows.ps1'  # <skill-dir> = folder containing this skill's SKILL.md
& $helper -Mode Pdf -Path 'approved\handout.pdf' -OutputDirectory $session -SourceId H1 -FirstPage 1 -LastPage 2
& $helper -Mode Pptx -Path 'approved\slides.pptx' -OutputDirectory $session -SourceId D1
& $helper -Mode Pptx -Path 'approved\slides.pptx' -OutputDirectory $session -SourceId D1-clean -RemoveAnnotations
& $helper -Mode ContactSheet -Path (Join-Path $session D1) -OutputDirectory $session -SourceId D1-overview
& $helper -Mode Docx -Path 'approved\papers.docx' -OutputDirectory $session -SourceId P1
& $helper -Mode OcrFiles -Path (Join-Path $session 'P1\images') -OutputDirectory $session -SourceId P1-ocr
& $helper -Mode Vtt -Path 'approved\lecture.vtt' -OutputDirectory $session -SourceId L1
```

Every invocation requires a new output subdirectory identified by `SourceId` and refuses to overwrite an existing one. Keep the session root separate from sources; choose a fresh ID when retrying. Read the page/slide/cue-labeled text output for source analysis: a long escaped JSON string can be truncated by file-reading tools.

### What the Fallbacks Do

- **PDF:** `Windows.Data.Pdf` renders selected PDF positions to PNG; `Windows.Media.Ocr` supplies approximate text using an already installed language. Test a known text page first: confirm total count, selected position, image readability, and nonempty OCR. If no OCR language exists, use `-RenderOnly` with a fresh ID and inspect the images; do not install a language pack. Verify equations/tables against rendered pages rather than trusting OCR.
- **PowerPoint:** COM `Presentations.Open(path, -1, 0, 0)` opens read-only without a document window. Export original `Slides` items at the deck's real aspect ratio. Keep `SlideIndex`, hidden status, editable text/table contents, and original count; verify the PNG count and fidelity. Image-only equations, group layouts, annotations, and speaker-note teaching may require further source inspection. The helper refuses an automation session that already has open presentations; it closes its own presentation and quits only when no other presentations remain. Never close unrelated documents or kill every Office process.
- **DOCX:** `.NET System.IO.Compression.ZipFile` with XML namespaces reads `word/document.xml` and `word/_rels/document.xml.rels` without Word. The first run's compilation contained 118 embedded images, including questions absent from plain text. Preserve paragraph/image relationships and headings. This is not full Word layout/equation rendering; inspect relevant originals and record unsupported image formats/external relationships.
- **VTT:** Readable cue output keeps IDs, timestamps, and speaker labels; an unmatched dialogue block must be investigated, not silently discarded. Source timestamps aid navigation, not a requirement to speak timestamps during teaching.
- **Contact sheets and image OCR:** Labeled sheets support triage and repeated-slide comparison; use full-resolution images for dense content. `OcrFiles` accounts for images separately, can resize oversized copies for OCR, and records unsupported formats. Empty OCR never establishes absence of content.

### Known Failures and Compatibility Details

- Word PDF import stalled on a six-page handout despite disabled alerts. Do not use it as the default fallback or repeatedly retry a blocked import. Opening a local PDF in the integrated browser did not expose readable text in that run. Neither observation establishes permanent lack of capability on later machines.
- Bridge `IAsyncOperation<T>` through the one-parameter generic `AsTask`, wait, and obtain its typed `.Result`. `OcrResult.Text` was null while `OcrResult.Lines.Text` worked.
- Use `StorageFile.OpenReadAsync()` with `IRandomAccessStreamWithContentType`; `OpenAsync(Read)` has a different result type.
- Serialize generic lists with `.ToArray()` and parenthesize concatenated IDs inside array literals.
- Assign `ConvertFrom-Json` directly before checking `.Count`. In Windows PowerShell 5.1, wrapping the pipeline in `@(...)` can create a single nested array and misleadingly report a count of one.
- All six helper modes were smoke-tested on 2026-11-17, including 103 original slide positions, 373 DOCX paragraphs, 118 embedded images, and 2,173 transcript cues. Existing-output refusal and unchanged original source hashes were checked. These are observations from that test, not a substitute for checking each new source.

## Validation and Durable Outputs

Keep course-specific answer calculators and coverage/schema validators in session temporary storage instead of adding course-specific logic to the shared helper. Validate results according to the invoking agent's task, not by imposing a course-pack contract on a direct teaching session.

Useful checks from the Windows run were SHA-256 source/asset inventories, matching every original slide position, exact equality between a course pack's ledger and topic checklist IDs, unique topic/question IDs, existing relative links, and PNG integrity. They supplement visual/source verification; they do not prove source completeness, actual learner coverage, or native Obsidian/MathJax rendering. Report what was actually checked and retain only needed durable assets.
