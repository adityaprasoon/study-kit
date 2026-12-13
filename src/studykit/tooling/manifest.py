"""Load the bundled per-platform tool manifest (research.md R4)."""

from __future__ import annotations

import json
import sys
from importlib import resources


class ManifestError(Exception):
    pass


def current_platform() -> str:
    if sys.platform == "darwin":
        return "macos"
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"


def load_manifest(platform: str | None = None) -> dict:
    platform = platform or current_platform()
    try:
        text = (resources.files("studykit.assets") / "manifests" / f"tools.{platform}.json").read_text(
            encoding="utf-8"
        )
    except (FileNotFoundError, ModuleNotFoundError) as exc:
        raise ManifestError(f"No tool manifest for platform {platform!r}") from exc
    return json.loads(text)
