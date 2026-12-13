"""Workspace state persistence (.studykit/state.json).

Fields and constraints: specs/001-cli-scaffolding/data-model.md.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

SCHEMA_VERSION = 1
STATE_DIR = ".studykit"
STATE_FILE = "state.json"
HARNESS_IDS = ("copilot", "claude-code", "cowork")


class StateError(Exception):
    """Corrupt, unreadable, or unsupported workspace state."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


@dataclass
class FileRecord:
    template_id: str
    harness: str | None
    sha256: str
    template_version: str

    def to_json(self) -> dict:
        return {
            "template_id": self.template_id,
            "harness": self.harness,
            "sha256": self.sha256,
            "template_version": self.template_version,
        }

    @classmethod
    def from_json(cls, d: dict) -> FileRecord:
        return cls(
            template_id=d["template_id"],
            harness=d.get("harness"),
            sha256=d["sha256"],
            template_version=d["template_version"],
        )


@dataclass
class Module:
    number: int
    title: str | None = None
    lectures: list[int] = field(default_factory=list)

    @property
    def folder_name(self) -> str:
        return f"Module {self.number} - {self.title}" if self.title else f"Module {self.number}"


@dataclass
class Subject:
    name: str
    structure: str = "module"  # v1: module only; future: lecture
    modules: dict[int, Module] = field(default_factory=dict)


@dataclass
class Workspace:
    schema_version: int
    studykit_version: str
    template_version: str
    harnesses: list[str]
    subjects: dict[str, Subject] = field(default_factory=dict)
    generated_files: dict[str, FileRecord] = field(default_factory=dict)

    @classmethod
    def new(cls, harnesses: list[str], template_version: str) -> Workspace:
        from studykit import __version__

        return cls(
            schema_version=SCHEMA_VERSION,
            studykit_version=__version__,
            template_version=template_version,
            harnesses=list(harnesses),
        )


def state_path(root: Path) -> Path:
    return root / STATE_DIR / STATE_FILE


def load_state(root: Path) -> Workspace | None:
    path = state_path(root)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StateError(
            f"Could not read {path}: {exc}. Fix or remove the file, then re-run."
        ) from exc
    version = data.get("schema_version")
    if version != SCHEMA_VERSION:
        raise StateError(
            f"Unsupported state version {version!r} in {path} "
            f"(this studykit-cli understands version {SCHEMA_VERSION}). "
            "Upgrade studykit-cli or migrate the workspace."
        )
    try:
        subjects = {
            name: Subject(
                name=name,
                structure=s.get("structure", "module"),
                modules={
                    int(n): Module(
                        number=int(n), title=m.get("title"), lectures=list(m.get("lectures", []))
                    )
                    for n, m in s.get("modules", {}).items()
                },
            )
            for name, s in data.get("subjects", {}).items()
        }
        return Workspace(
            schema_version=version,
            studykit_version=data.get("studykit_version", ""),
            template_version=data.get("template_version", ""),
            harnesses=list(data["harnesses"]),
            subjects=subjects,
            generated_files={
                p: FileRecord.from_json(r) for p, r in data.get("generated_files", {}).items()
            },
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise StateError(f"Malformed {path}: {exc}. Fix or remove the file, then re-run.") from exc


def save_state(root: Path, ws: Workspace) -> None:
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "schema_version": ws.schema_version,
        "studykit_version": ws.studykit_version,
        "template_version": ws.template_version,
        "harnesses": ws.harnesses,
        "subjects": {
            name: {
                "structure": s.structure,
                "modules": {
                    str(n): {"title": m.title, "lectures": m.lectures}
                    for n, m in s.modules.items()
                },
            }
            for name, s in ws.subjects.items()
        },
        "generated_files": {p: r.to_json() for p, r in ws.generated_files.items()},
    }
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
