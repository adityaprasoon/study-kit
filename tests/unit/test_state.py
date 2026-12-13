import json

import pytest

from studykit.core.state import (
    SCHEMA_VERSION,
    FileRecord,
    StateError,
    Workspace,
    load_state,
    save_state,
    sha256_bytes,
    sha256_file,
)


def test_roundtrip(workspace):
    ws = Workspace.new(harnesses=["copilot"], template_version="0.1.0")
    ws.generated_files[".github/agents/teach-me.agent.md"] = FileRecord(
        template_id="copilot/wrapper", harness="copilot",
        sha256=sha256_bytes(b"x"), template_version="0.1.0",
    )
    save_state(workspace, ws)
    loaded = load_state(workspace)
    assert loaded is not None
    assert loaded.schema_version == SCHEMA_VERSION
    assert loaded.harnesses == ["copilot"]
    rec = loaded.generated_files[".github/agents/teach-me.agent.md"]
    assert rec.sha256 == sha256_bytes(b"x")
    assert rec.template_version == "0.1.0"
    assert rec.template_id == "copilot/wrapper"


def test_missing_state_returns_none(workspace):
    assert load_state(workspace) is None


def test_corrupt_state_actionable_error(workspace):
    d = workspace / ".studykit"
    d.mkdir()
    (d / "state.json").write_text("{not json")
    with pytest.raises(StateError, match="state.json"):
        load_state(workspace)


def test_unknown_schema_version_actionable_error(workspace):
    d = workspace / ".studykit"
    d.mkdir()
    (d / "state.json").write_text(json.dumps({"schema_version": 999}))
    with pytest.raises(StateError, match="version"):
        load_state(workspace)


def test_sha256_file_matches_bytes(workspace):
    p = workspace / "f.txt"
    p.write_bytes(b"hello")
    assert sha256_file(p) == sha256_bytes(b"hello")
