"""Asset resolution: project overrides win over bundled package data.

Assets are stored UNDOTTED in the package and mapped to dotted destination
paths by adapters (research.md R3). Override root: .studykit/templates/.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path


class AssetError(Exception):
    """Missing or unreadable template asset."""


def _override_path(root: Path, relpath: str) -> Path:
    rel = relpath.removeprefix("templates/")
    return root / ".studykit" / "templates" / rel


def load_asset(root: Path, relpath: str) -> bytes:
    override = _override_path(root, relpath)
    if override.is_file():
        return override.read_bytes()
    parts = relpath.split("/")
    try:
        res = resources.files("studykit.assets")
        for part in parts:
            res = res / part
        if res.is_file():
            return res.read_bytes()
    except (FileNotFoundError, ModuleNotFoundError) as exc:
        raise AssetError(f"Asset not found: {relpath}") from exc
    raise AssetError(f"Asset not found: {relpath}")


def list_assets(relpath: str) -> list[str]:
    """List asset files under a package directory (recursively), as relpaths."""
    parts = relpath.split("/")
    res = resources.files("studykit.assets")
    for part in parts:
        res = res / part
    out: list[str] = []

    def walk(node, prefix: str) -> None:
        for child in node.iterdir():
            child_rel = f"{prefix}/{child.name}"
            if child.is_dir():
                walk(child, child_rel)
            elif child.is_file():
                out.append(child_rel)

    walk(res, relpath)
    return sorted(out)
