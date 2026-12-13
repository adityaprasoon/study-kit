from studykit.core.applier import apply_plan
from studykit.core.plan import PlanItem, classify
from studykit.core.state import FileRecord, Workspace, sha256_bytes


def file_item(path, content, template_id="t"):
    return PlanItem(path=path, kind="file", content=content, template_id=template_id)


def dir_item(path):
    return PlanItem(path=path, kind="dir")


def ws_with_record(path, content, template_version="0.1.0"):
    ws = Workspace.new(harnesses=["copilot"], template_version=template_version)
    ws.generated_files[path] = FileRecord(
        template_id="t", harness=None, sha256=sha256_bytes(content),
        template_version=template_version,
    )
    return ws


def test_new_file_and_dir(workspace):
    ws = Workspace.new(harnesses=["copilot"], template_version="0.1.0")
    items = [dir_item("AAS"), file_item("AAS/.gitkeep", b"")]
    result = classify(workspace, items, ws)
    assert [s for _, s in result] == ["new", "new"]
    apply_plan(workspace, result, ws)
    assert (workspace / "AAS" / ".gitkeep").exists()
    assert "AAS/.gitkeep" in ws.generated_files


def test_identical_existing_skipped(workspace):
    (workspace / "f.md").write_bytes(b"same")
    ws = ws_with_record("f.md", b"same")
    result = classify(workspace, [file_item("f.md", b"same")], ws)
    assert result[0][1] == "skip-identical"


def test_untracked_existing_file_conflict(workspace):
    (workspace / "f.md").write_bytes(b"mine")
    ws = Workspace.new(harnesses=["copilot"], template_version="0.1.0")
    result = classify(workspace, [file_item("f.md", b"generated")], ws)
    assert result[0][1] == "conflict-user-file"
    apply_plan(workspace, result, ws)
    assert (workspace / "f.md").read_bytes() == b"mine"


def test_user_edited_never_silently_overwritten(workspace):
    (workspace / "f.md").write_bytes(b"hand edited")
    ws = ws_with_record("f.md", b"original")
    result = classify(workspace, [file_item("f.md", b"new version")], ws, upgrade=True)
    assert result[0][1] == "user-edited"
    apply_plan(workspace, result, ws, upgrade=True)
    assert (workspace / "f.md").read_bytes() == b"hand edited"


def test_untouched_stale_refresh_only_in_upgrade(workspace):
    (workspace / "f.md").write_bytes(b"original")
    ws = ws_with_record("f.md", b"original")
    item = file_item("f.md", b"new version")
    add_result = classify(workspace, [item], ws)
    assert add_result[0][1] == "stale"
    apply_plan(workspace, add_result, ws)
    assert (workspace / "f.md").read_bytes() == b"original"
    up_result = classify(workspace, [item], ws, upgrade=True)
    assert up_result[0][1] == "refresh"
    apply_plan(workspace, up_result, ws, upgrade=True)
    assert (workspace / "f.md").read_bytes() == b"new version"
    assert ws.generated_files["f.md"].sha256 == sha256_bytes(b"new version")


def test_force_replaces_conflict_and_user_edited(workspace):
    (workspace / "c.md").write_bytes(b"mine")
    (workspace / "e.md").write_bytes(b"edited")
    ws = ws_with_record("e.md", b"original")
    items = [file_item("c.md", b"gen"), file_item("e.md", b"new")]
    result = classify(workspace, items, ws, upgrade=True)
    apply_plan(workspace, result, ws, upgrade=True, force=True)
    assert (workspace / "c.md").read_bytes() == b"gen"
    assert (workspace / "e.md").read_bytes() == b"new"


def test_dry_run_writes_nothing(workspace):
    ws = Workspace.new(harnesses=["copilot"], template_version="0.1.0")
    items = [dir_item("X"), file_item("X/f.md", b"data")]
    result = classify(workspace, items, ws)
    apply_plan(workspace, result, ws, dry_run=True)
    assert not (workspace / "X").exists()
    assert ws.generated_files == {}
    # plan identical to real run afterwards
    apply_plan(workspace, result, ws)
    assert (workspace / "X" / "f.md").read_bytes() == b"data"
