"""Tooling record persistence (.studykit/tools.json) + human/JSON reports."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from studykit.tooling.manifest import current_platform
from studykit.tooling.probe import probe_all

TOOLS_FILE = "tools.json"


def tools_path(root: Path) -> Path:
    return root / ".studykit" / TOOLS_FILE


def load_tools(root: Path) -> dict | None:
    p = tools_path(root)
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def run_check(root: Path, manifest: dict, preferences: dict[str, str] | None = None) -> dict:
    existing = load_tools(root) or {}
    prefs = dict(existing.get("preferences", {}))
    if preferences:
        prefs.update(preferences)
    record = {
        "platform": current_platform(),
        "probed_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "capabilities": probe_all(manifest, root, prefs),
        "preferences": prefs,
    }
    return record


def save_tools(root: Path, record: dict) -> None:
    p = tools_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def human_report(record: dict) -> list[str]:
    lines = [f"Tooling check ({record['platform']}, probed {record['probed_at']}):"]
    for cap, rec in record["capabilities"].items():
        if rec["resolved_tool"]:
            lines.append(f"  [ok]      {cap}: {rec['resolved_tool']} ({rec['access']})")
        else:
            lines.append(f"  [missing] {cap}: no available tool")
            if rec.get("suggestion"):
                lines.append(f"            suggestion: {rec['suggestion']}")
    lines.append("Nothing was installed or changed; suggestions only.")
    return lines
