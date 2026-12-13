"""Harness adapter protocol + registry. Adapters emit plans; they never write."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from studykit.core.plan import PlanItem


class HarnessAdapter(Protocol):
    id: str
    display_name: str

    def file_plan(self, root: Path) -> list[PlanItem]: ...


_REGISTRY: dict[str, HarnessAdapter] = {}


def register(adapter: HarnessAdapter) -> None:
    _REGISTRY[adapter.id] = adapter


def get(harness_id: str) -> HarnessAdapter | None:
    return _REGISTRY.get(harness_id)


def all_ids() -> list[str]:
    return sorted(_REGISTRY)


def load_builtin_adapters() -> None:
    from studykit.integrations import claude_code, copilot, cowork

    for module in (copilot, claude_code, cowork):
        register(module.ADAPTER)
