from pathlib import Path

from studykit.tooling import probe
from studykit.tooling.report import human_report, run_check


def mini_manifest(prefixes=None):
    m = {
        "platform": "macos",
        "capabilities": {
            "text-search": {
                "candidates": [
                    {"tool": "rg", "probe": "which", "names": ["rg"]},
                    {"tool": "grep", "probe": "which", "names": ["grep"]},
                ],
                "suggestion": "install ripgrep",
            },
            "ocr": {"candidates": [], "suggestion": "no OCR bundled"},
        },
    }
    if prefixes:
        m["extra_prefixes"] = prefixes
    return m


def test_fallback_order(monkeypatch, workspace):
    monkeypatch.setattr(probe.shutil, "which", lambda n: "/usr/bin/grep" if n == "grep" else None)
    caps = probe.probe_all(mini_manifest(), workspace)
    assert caps["text-search"]["resolved_tool"] == "grep"
    assert caps["text-search"]["access"] == "/usr/bin/grep"
    assert [c["available"] for c in caps["text-search"]["candidates"]] == [False, True]


def test_preference_overrides_order(monkeypatch, workspace):
    monkeypatch.setattr(
        probe.shutil, "which",
        lambda n: {"rg": "/bin/rg", "grep": "/usr/bin/grep"}.get(n),
    )
    caps = probe.probe_all(mini_manifest(), workspace, preferences={"text-search": "grep"})
    assert caps["text-search"]["resolved_tool"] == "grep"


def test_macos_prefix_probe(monkeypatch, workspace, tmp_path):
    prefix = tmp_path / "brew-bin"
    prefix.mkdir()
    fake = prefix / "rg"
    fake.write_text("#!/bin/sh\n")
    monkeypatch.setattr(probe, "current_platform", lambda: "macos")
    monkeypatch.setattr(probe.shutil, "which", lambda n: None)
    caps = probe.probe_all(mini_manifest(prefixes=[str(prefix)]), workspace)
    assert caps["text-search"]["resolved_tool"] == "rg"
    assert caps["text-search"]["access"] == str(fake)


def test_windows_only_probes_inert_on_macos(monkeypatch, workspace):
    monkeypatch.setattr(probe, "current_platform", lambda: "macos")
    m = {"capabilities": {"pdf-text": {"candidates": [
        {"tool": "windows-helper-pdf", "probe": "powershell-helper", "mode": "Pdf"},
    ], "suggestion": "use helper"}}}
    caps = probe.probe_all(m, workspace)
    assert caps["pdf-text"]["resolved_tool"] is None
    assert caps["pdf-text"]["suggestion"] == "use helper"


def test_missing_suggestion_only(monkeypatch, workspace):
    monkeypatch.setattr(probe.shutil, "which", lambda n: None)
    caps = probe.probe_all(mini_manifest(), workspace)
    assert caps["text-search"]["resolved_tool"] is None
    assert caps["text-search"]["suggestion"] == "install ripgrep"
    assert caps["ocr"]["resolved_tool"] is None


def test_run_check_merges_preferences(monkeypatch, workspace):
    monkeypatch.setattr(probe.shutil, "which", lambda n: "/bin/" + n)
    r1 = run_check(workspace, mini_manifest(), preferences={"text-search": "grep"})
    from studykit.tooling.report import save_tools
    save_tools(workspace, r1)
    r2 = run_check(workspace, mini_manifest())
    assert r2["preferences"] == {"text-search": "grep"}
    assert r2["capabilities"]["text-search"]["resolved_tool"] == "grep"
    text = "\n".join(human_report(r2))
    assert "Nothing was installed" in text
