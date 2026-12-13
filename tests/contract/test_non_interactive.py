"""SC-004: scripted runs never wait for input; fail fast; stderr-only errors.

All run_cli invocations use stdin=DEVNULL. Interactive branching (prompt,
confirm, abort) is tested in-process with patched TTY detection: real-PTY
input plumbing is unreliable in sandboxed CI environments. Real-terminal
prompt behavior is a manual quickstart check.
"""

import time
from pathlib import Path

import typer
from typer.testing import CliRunner

from studykit import cli as cli_mod


def tree(root: Path) -> dict:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*") if p.is_file() and ".studykit" not in p.parts
    }


def test_all_commands_complete_without_input(run_cli, workspace):
    seq = [
        ("init", "--harness", "copilot", "--non-interactive"),
        ("add", "subject", "AAS", "--non-interactive"),
        ("add", "module", "1", "--lectures", "1", "--non-interactive"),
        ("add", "chapter", "2", "--non-interactive"),
    ]
    start = time.monotonic()
    for args in seq:
        r = run_cli(*args)
        assert r.returncode == 0, (args, r.stderr)
    assert time.monotonic() - start < 30


def test_missing_selection_fails_fast(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    assert run_cli("add", "subject", "A", "--non-interactive").returncode == 0
    assert run_cli("add", "subject", "B", "--non-interactive").returncode == 0
    start = time.monotonic()
    r = run_cli("add", "module", "1", "--non-interactive")
    assert r.returncode == 2
    assert time.monotonic() - start < 10
    assert "--subject" in r.stderr


def test_errors_only_on_stderr(run_cli, workspace):
    r = run_cli("init", "--harness", "bogus", "--non-interactive")
    assert r.returncode == 2
    assert "error" not in r.stdout.lower()
    assert r.stderr.strip()
    r = run_cli("add", "subject", "AAS", "--non-interactive")  # uninitialized
    assert r.returncode == 2
    assert "error" not in r.stdout.lower()


def test_interactive_prompt_parity(monkeypatch, tmp_path):
    """Interactive init prompts for harness; accepting default == flag path."""
    a, b = tmp_path / "auto", tmp_path / "manual"
    a.mkdir(); b.mkdir()
    runner = CliRunner()
    r = runner.invoke(cli_mod.app, ["init", "--harness", "copilot", "--non-interactive", "--root", str(a)])
    assert r.exit_code == 0, r.output

    asked = []
    monkeypatch.setattr(cli_mod, "is_interactive", lambda ctx: True)
    monkeypatch.setattr(typer, "prompt", lambda text, default=None, **kw: asked.append(text) or default)
    r = runner.invoke(cli_mod.app, ["init", "--root", str(b)])
    assert r.exit_code == 0, r.output
    assert asked and "harness" in asked[0].lower()
    assert tree(a) == tree(b)


def test_non_empty_dir_interactive_abort(monkeypatch, tmp_path):
    root = tmp_path / "ws"
    root.mkdir()
    (root / "user.txt").write_text("mine")
    monkeypatch.setattr(cli_mod, "is_interactive", lambda ctx: True)
    monkeypatch.setattr(typer, "confirm", lambda *a, **kw: False)
    r = CliRunner().invoke(cli_mod.app, ["init", "--harness", "copilot", "--root", str(root)])
    assert r.exit_code == 2
    assert not (root / ".studykit").exists()
    assert (root / "user.txt").read_text(encoding="utf-8") == "mine"
