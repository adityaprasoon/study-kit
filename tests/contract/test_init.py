import json

EXPECTED_HARNESSES = ("claude-code", "copilot", "cowork")


def test_init_default_copilot_non_interactive(run_cli, workspace):
    r = run_cli("init", "--non-interactive")
    assert r.returncode == 0, r.stderr
    state = json.loads((workspace / ".studykit/state.json").read_text(encoding="utf-8"))
    assert state["harnesses"] == ["copilot"]
    assert (workspace / ".studykit/tools.json").exists()
    assert (workspace / ".github/agents/teach-me.agent.md").exists()


def test_init_explicit_harness(run_cli, workspace):
    for h in EXPECTED_HARNESSES:
        r = run_cli("init", "--harness", h, "--non-interactive", cwd=workspace)
        assert r.returncode == 0, r.stderr


def test_init_invalid_harness_creates_nothing(run_cli, workspace):
    r = run_cli("init", "--harness", "bogus", "--non-interactive")
    assert r.returncode == 2
    assert "bogus" in r.stderr or "supported" in r.stderr.lower()
    for h in EXPECTED_HARNESSES:
        assert h in r.stderr
    assert not (workspace / ".studykit").exists()
    assert list(workspace.iterdir()) == []


def test_init_root_flag_targets_other_dir(run_cli, workspace, tmp_path):
    other = tmp_path / "elsewhere"
    other.mkdir()
    r = run_cli("init", "--harness", "copilot", "--root", str(other), "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert (other / ".studykit/state.json").exists()
    assert not (workspace / ".studykit").exists()


def test_init_non_empty_preserves_user_files(run_cli, workspace):
    (workspace / "mine.txt").write_text("keep me")
    r = run_cli("init", "--harness", "copilot", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert (workspace / "mine.txt").read_text(encoding="utf-8") == "keep me"


def test_init_rerun_idempotent(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0

    def snapshot():
        return {
            p.relative_to(workspace).as_posix(): p.read_bytes()
            for p in workspace.rglob("*") if p.is_file()
        }

    first = snapshot()
    r = run_cli("init", "--harness", "copilot", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert snapshot() == first


def test_init_creates_no_subjects_or_notes(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    assert not list(workspace.glob("*/Module*"))
    assert not list(workspace.rglob("*.questionnaire.md"))
    state = json.loads((workspace / ".studykit/state.json").read_text(encoding="utf-8"))
    assert state["subjects"] == {}


def test_init_dry_run_writes_nothing(run_cli, workspace):
    r = run_cli("init", "--harness", "copilot", "--non-interactive", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert list(workspace.iterdir()) == []
    assert ".github/agents/teach-me.agent.md" in r.stdout


def test_init_corrupt_state_exit_1(run_cli, workspace):
    d = workspace / ".studykit"
    d.mkdir()
    (d / "state.json").write_text("{broken")
    r = run_cli("init", "--harness", "copilot", "--non-interactive")
    assert r.returncode == 1
    assert "state.json" in r.stderr
