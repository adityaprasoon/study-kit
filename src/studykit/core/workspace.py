"""Workspace detection and subject/module operations."""

from __future__ import annotations

import re
from pathlib import Path

from studykit.core.plan import PlanItem
from studykit.core.state import Module, Subject, Workspace, load_state

_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


class WorkspaceError(Exception):
    """Usage/validation error (exit 2)."""


def require_workspace(root: Path) -> Workspace:
    ws = load_state(root)
    if ws is None:
        raise WorkspaceError(
            f"No studykit-cli workspace at {root}. Run `studykit-cli init` first."
        )
    return ws


def validate_name(name: str) -> None:
    if not name or name in (".", "..") or _UNSAFE.search(name) or name.startswith("."):
        raise WorkspaceError(
            f"Invalid name {name!r}: use a plain folder name without path separators "
            "or reserved characters."
        )


SUBJECT_MANDATORY = (
    "Subject Material/Reference Question Papers",
    "attachments",
)


def validate_number(value: str, label: str) -> int:
    try:
        n = int(value)
    except ValueError:
        raise WorkspaceError(f"{label} must be a positive integer, got {value!r}.") from None
    if n < 1:
        raise WorkspaceError(f"{label} must be >= 1, got {n}.")
    return n


def parse_lectures(raw: str) -> list[int]:
    numbers = []
    for part in raw.split(","):
        part = part.strip()
        if part:
            n = validate_number(part, "Lecture number")
            if n not in numbers:
                numbers.append(n)
    if not numbers:
        raise WorkspaceError("No lecture numbers given.")
    return numbers


def _dir_items(base: str, dirs: tuple[str, ...] | list[str]) -> list[PlanItem]:
    items = []
    for d in dirs:
        path = f"{base}/{d}"
        items.append(PlanItem(path=path, kind="dir"))
        # keep empty mandatory folders trackable in git repos
        items.append(PlanItem(path=f"{path}/.gitkeep", kind="file", content=b"", template_id="gitkeep"))
    return items


def subject_plan(ws: Workspace, name: str) -> list[PlanItem]:
    validate_name(name)
    if name not in ws.subjects:
        ws.subjects[name] = Subject(name=name, structure="module")
    return _dir_items(name, SUBJECT_MANDATORY)


def resolve_subject(ws: Workspace, subject: str | None) -> str:
    if subject is not None:
        if subject not in ws.subjects:
            raise WorkspaceError(f"Unknown subject {subject!r}. Add it first: studykit-cli add subject {subject}")
        return subject
    if len(ws.subjects) == 1:
        return next(iter(ws.subjects))
    if not ws.subjects:
        raise WorkspaceError("No subjects yet. Add one first: studykit-cli add subject <NAME>")
    raise WorkspaceError(
        "Multiple subjects exist; specify --subject NAME (" + ", ".join(sorted(ws.subjects)) + ")."
    )


def module_plan(
    ws: Workspace,
    subject_name: str,
    number: int,
    title: str | None,
    lectures: list[int],
) -> list[PlanItem]:
    subject = ws.subjects[subject_name]
    module = subject.modules.get(number)
    if module is None:
        module = Module(number=number, title=title)
        subject.modules[number] = module
    elif title and module.title is None:
        module.title = title
    for k in lectures:
        if k not in module.lectures:
            module.lectures.append(k)
    module.lectures.sort()
    base = f"{subject_name}/{module.folder_name}"
    dirs = [f"Lecture {k}" for k in lectures]
    items = [PlanItem(path=base, kind="dir")]
    items += _dir_items(base, dirs)
    return items
