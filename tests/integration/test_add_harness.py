import itertools
import json

HARNESSES = ("copilot", "claude-code", "cowork")


def harness_files(root, harness):
    prefixes = {
        "copilot": (".github/",),
        "claude-code": (".claude/",),
        "cowork": (".studykit/dist/",),
    }[harness]
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and any(p.relative_to(root).as_posix().startswith(x) for x in prefixes)
    }


def test_add_requires_workspace(run_cli, workspace):
    r = run_cli("add", "harness", "claude-code", "--non-interactive")
    assert r.returncode == 2
    assert "init" in r.stderr


def test_invalid_harness(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    r = run_cli("add", "harness", "bogus", "--non-interactive")
    assert r.returncode == 2
    for h in HARNESSES:
        assert h in r.stderr


def test_pairwise_add_preserves_first(run_cli, tmp_path):
    for a, b in itertools.permutations(HARNESSES, 2):
        root = tmp_path / f"{a}-{b}"
        root.mkdir()
        assert run_cli("init", "--harness", a, "--non-interactive", cwd=root).returncode == 0
        before = harness_files(root, a)
        claude_before = (root / "CLAUDE.md").read_bytes() if (root / "CLAUDE.md").exists() else None
        r = run_cli("add", "harness", b, "--non-interactive", cwd=root)
        assert r.returncode == 0, (a, b, r.stderr)
        assert harness_files(root, a) == before, f"{a} files changed when adding {b}"
        if claude_before is not None:
            assert (root / "CLAUDE.md").read_bytes() == claude_before
        state = json.loads((root / ".studykit/state.json").read_text(encoding="utf-8"))
        assert set(state["harnesses"]) == {a, b}


def test_readd_idempotent(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    assert run_cli("add", "harness", "claude-code", "--non-interactive").returncode == 0

    def snap():
        return {p.relative_to(workspace).as_posix(): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}

    first = snap()
    r = run_cli("add", "harness", "claude-code", "--non-interactive")
    assert r.returncode == 0
    assert snap() == first


def test_user_edited_agent_file_preserved(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    target = workspace / ".github/agents/teach-me.agent.md"
    target.write_text("my custom agent")
    r = run_cli("add", "harness", "copilot", "--non-interactive")
    assert r.returncode == 0
    assert target.read_text(encoding="utf-8") == "my custom agent"
    assert "user-edited" in r.stdout or "conflict" in r.stdout
