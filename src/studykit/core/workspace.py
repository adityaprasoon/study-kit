"""Workspace detection and subject/module operations."""

from __future__ import annotations

import re
from pathlib import Path

from studykit.core.state import Workspace, load_state

_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


class WorkspaceError(Exception):
    """Usage/validation error (exit 2)."""


def require_workspace(root: Path) -> Workspace:
    ws = load_state(root)
    if ws is None:
        raise WorkspaceError(
            f"No study-kit workspace at {root}. Run `study-kit init` first."
        )
    return ws


def validate_name(name: str) -> None:
    if not name or name in (".", "..") or _UNSAFE.search(name) or name.startswith("."):
        raise WorkspaceError(
            f"Invalid name {name!r}: use a plain folder name without path separators "
            "or reserved characters."
        )
