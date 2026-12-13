import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """Empty isolated workspace root."""
    root = tmp_path / "ws"
    root.mkdir()
    return root


@pytest.fixture
def run_cli(workspace: Path, monkeypatch):
    """Invoke the CLI in-process via typer's runner-safe subprocess wrapper.

    Uses subprocess with closed stdin so any accidental prompt fails/hangs
    detectably rather than reading the test runner's stdin.
    """
    repo_src = str(Path(__file__).resolve().parents[1] / "src")

    def _run(*args: str, cwd: Path | None = None, env_extra: dict | None = None):
        env = dict(os.environ)
        env["PYTHONPATH"] = repo_src + os.pathsep + env.get("PYTHONPATH", "")
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [sys.executable, "-m", "studykit", *args],
            cwd=str(cwd or workspace),
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    return _run
