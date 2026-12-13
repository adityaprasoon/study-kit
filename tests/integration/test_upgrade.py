import json


def init(run_cli):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0


def test_upgrade_requires_workspace(run_cli, workspace):
    r = run_cli("upgrade", "--non-interactive")
    assert r.returncode == 2


def test_untouched_refresh(run_cli, workspace):
    init(run_cli)
    target = workspace / ".github/agents/teach-me.agent.md"
    # simulate older generated content: rewrite file AND its recorded hash
    target.write_text("old generated wrapper")
    state_path = workspace / ".studykit/state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    import hashlib
    state["generated_files"][".github/agents/teach-me.agent.md"]["sha256"] = hashlib.sha256(b"old generated wrapper").hexdigest()
    state["generated_files"][".github/agents/teach-me.agent.md"]["template_version"] = "0.0.1"
    state_path.write_text(json.dumps(state))
    r = run_cli("upgrade", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert "refreshed" in r.stdout
    assert "teach-me" in target.read_text(encoding="utf-8") and target.read_text(encoding="utf-8") != "old generated wrapper"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    rec = state["generated_files"][".github/agents/teach-me.agent.md"]
    assert rec["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()


def test_user_edited_skipped_then_forced(run_cli, workspace):
    init(run_cli)
    target = workspace / ".github/instructions/mathjax.instructions.md"
    target.write_text("my own math rules")
    r = run_cli("upgrade", "--non-interactive")
    assert r.returncode == 0
    assert target.read_text(encoding="utf-8") == "my own math rules"
    assert "user-edited" in r.stdout
    r = run_cli("upgrade", "--non-interactive", "--force")
    assert r.returncode == 0
    assert target.read_text(encoding="utf-8") != "my own math rules"
    assert "force-replaced" in r.stdout


def test_deleted_generated_file_regenerated(run_cli, workspace):
    init(run_cli)
    target = workspace / ".github/copilot-instructions.md"
    target.unlink()
    r = run_cli("upgrade", "--non-interactive")
    assert r.returncode == 0
    assert target.exists()


def test_user_content_never_touched(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    notes = workspace / "AAS/Module 1 - Intro.md"
    notes.write_text("agent-written notes")
    slides = workspace / "AAS/attachments/deck.pdf"
    slides.write_bytes(b"%PDF fake")
    r = run_cli("upgrade", "--non-interactive", "--force")
    assert r.returncode == 0
    assert notes.read_text(encoding="utf-8") == "agent-written notes"
    assert slides.read_bytes() == b"%PDF fake"


def test_upgrade_noop_on_current_workspace(run_cli, workspace):
    init(run_cli)
    before = {p.relative_to(workspace).as_posix(): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}
    r = run_cli("upgrade", "--non-interactive")
    assert r.returncode == 0, r.stderr
    after = {p.relative_to(workspace).as_posix(): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}
    assert before == after
