"""Single write path: dry-run reporting and add-only / upgrade application.

Invariants per data-model.md: only `new` is written by default; `refresh`,
`user-edited`, and `conflict-user-file` are written only under upgrade with
hash-guard rules (`user-edited`/`conflict-user-file` require force).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from studykit.core.plan import PlanItem, new_content_hash
from studykit.core.state import FileRecord, Workspace


@dataclass
class ApplySummary:
    created: list[str] = field(default_factory=list)
    refreshed: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    stale: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    user_edited: list[str] = field(default_factory=list)
    forced: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        out = []
        for label, items in (
            ("created", self.created),
            ("refreshed", self.refreshed),
            ("skipped (identical)", self.skipped),
            ("stale (use `studykit-cli upgrade`)", self.stale),
            ("conflicts (user files; use --force to replace)", self.conflicts),
            ("user-edited (preserved; use upgrade --force to replace)", self.user_edited),
            ("force-replaced", self.forced),
        ):
            if items:
                out.append(f"{label}: {len(items)}")
                out.extend(f"  {p}" for p in items)
        return out


def apply_plan(
    root: Path,
    classified: list[tuple[PlanItem, str]],
    ws: Workspace,
    dry_run: bool = False,
    upgrade: bool = False,
    force: bool = False,
) -> ApplySummary:
    summary = ApplySummary()
    for item, status in classified:
        target = root / item.path
        writable = status == "new" or (
            upgrade and (status == "refresh" or (force and status in ("user-edited", "conflict-user-file")))
        ) or (force and status == "conflict-user-file")
        if status == "skip-identical":
            summary.skipped.append(item.path)
            continue
        if not writable:
            if status == "stale":
                summary.stale.append(item.path)
            elif status == "user-edited":
                summary.user_edited.append(item.path)
            elif status == "conflict-user-file":
                summary.conflicts.append(item.path)
            continue
        if not dry_run:
            if item.kind == "dir":
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(item.content if item.content is not None else b"")
                ws.generated_files[item.path] = FileRecord(
                    template_id=item.template_id or "",
                    harness=item.harness,
                    sha256=new_content_hash(item),
                    template_version=ws.template_version,
                )
        if status == "new":
            summary.created.append(item.path)
        elif force and status in ("user-edited", "conflict-user-file"):
            summary.forced.append(item.path)
        else:
            summary.refreshed.append(item.path)
    return summary
