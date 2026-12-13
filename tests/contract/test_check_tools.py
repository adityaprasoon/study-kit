import json

CAPS = {"text-search", "pdf-text", "pdf-info", "pdf-render", "pptx-export", "docx-read", "ocr", "vtt-read", "python"}


def init(run_cli):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0


def test_check_tools_requires_workspace(run_cli, workspace):
    r = run_cli("check-tools")
    assert r.returncode == 2
    assert "init" in r.stderr


def test_check_tools_json_shape(run_cli, workspace):
    init(run_cli)
    r = run_cli("check-tools", "--json")
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["platform"] in ("macos", "linux", "windows")
    assert set(data["capabilities"]) == CAPS
    assert data["probed_at"]
    saved = json.loads((workspace / ".studykit/tools.json").read_text(encoding="utf-8"))
    assert set(saved["capabilities"]) == CAPS


def test_check_tools_exit_0_with_missing_tools(run_cli, workspace):
    init(run_cli)
    r = run_cli("check-tools", "--json")
    assert r.returncode == 0
    data = json.loads(r.stdout)
    if data["platform"] == "windows":
        # Windows resolves OCR via the bundled PowerShell helper; exit 0 asserted above
        assert data["capabilities"]["ocr"]["resolved_tool"] in (None, "windows-helper-ocr")
    else:
        assert data["capabilities"]["ocr"]["resolved_tool"] is None  # none bundled
        assert "suggestion" in data["capabilities"]["ocr"]


def test_prefer_persisted_and_honored(run_cli, workspace):
    init(run_cli)
    probe = json.loads(run_cli("check-tools", "--json").stdout)
    fallback = probe["capabilities"]["text-search"]["candidates"][1]["tool"]  # grep / select-string
    r = run_cli("check-tools", "--prefer", f"text-search={fallback}", "--json")
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["preferences"]["text-search"] == fallback
    assert data["capabilities"]["text-search"]["resolved_tool"] == fallback
    saved = json.loads((workspace / ".studykit/tools.json").read_text(encoding="utf-8"))
    assert saved["preferences"]["text-search"] == fallback
    # persists across re-probe without flag
    r = run_cli("check-tools", "--json")
    assert json.loads(r.stdout)["capabilities"]["text-search"]["resolved_tool"] == fallback


def test_prefer_unknown_capability_or_tool_rejected(run_cli, workspace):
    init(run_cli)
    r = run_cli("check-tools", "--prefer", "bogus=rg")
    assert r.returncode == 2
    r = run_cli("check-tools", "--prefer", "text-search=not-a-tool")
    assert r.returncode == 2


def test_check_tools_dry_run_writes_nothing(run_cli, workspace):
    init(run_cli)
    before = (workspace / ".studykit/tools.json").read_bytes()
    r = run_cli("check-tools", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert (workspace / ".studykit/tools.json").read_bytes() == before
