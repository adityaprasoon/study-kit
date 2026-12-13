"""File plans and add-only status classification.

Statuses per specs/001-cli-scaffolding/data-model.md (FilePlan.status).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from studykit.core.state import Workspace, sha256_bytes, sha256_file

STATUSES = ("new", "skip-identical", "conflict-user-file", "user-edited", "stale", "refresh")


@dataclass
class PlanItem:
    path: str  # workspace-relative, forward slashes
    kind: str  # "file" | "dir"
    content: bytes | None = None
    template_id: str | None = None
    harness: str | None = None


def classify(
    root: Path,
    items: list[PlanItem],
    ws: Workspace,
    upgrade: bool = False,
) -> list[tuple[PlanItem, str]]:
    result: list[tuple[PlanItem, str]] = []
    for item in items:
        target = root / item.path
        if item.kind == "dir":
            result.append((item, "skip-identical" if target.is_dir() else "new"))
            continue
        data = item.content if item.content is not None else b""
        record = ws.generated_files.get(item.path)
        if not target.exists():
            result.append((item, "new"))
        elif not target.is_file():
            result.append((item, "conflict-user-file"))
        elif target.read_bytes() == data:
            result.append((item, "skip-identical"))
        elif record is None:
            result.append((item, "conflict-user-file"))
        elif sha256_file(target) != record.sha256:
            result.append((item, "user-edited"))
        elif upgrade:
            result.append((item, "refresh"))
        else:
            result.append((item, "stale"))
    return result


def new_content_hash(item: PlanItem) -> str:
    return sha256_bytes(item.content if item.content is not None else b"")
