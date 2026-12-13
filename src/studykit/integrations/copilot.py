"""GitHub Copilot adapter: .github/agents wrapper + .github/skills skill core + instructions."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from studykit.core.plan import PlanItem
from studykit.core.templates import list_assets, load_asset

SKILL_SRC = "templates/skill/teach-me"
SKILL_DST = ".github/skills/teach-me"


def skill_plan_items(root: Path, dst_dir: str, harness: str) -> list[PlanItem]:
    """Shared skill-core rendering: identical bytes into any harness skill dir."""
    items = []
    for rel in list_assets(SKILL_SRC):
        suffix = rel.removeprefix(SKILL_SRC + "/")
        items.append(
            PlanItem(
                path=f"{dst_dir}/{suffix}",
                kind="file",
                content=load_asset(root, rel),
                template_id=rel,
                harness=harness,
            )
        )
    return items


@dataclass
class CopilotAdapter:
    id: str = "copilot"
    display_name: str = "GitHub Copilot"

    def file_plan(self, root: Path) -> list[PlanItem]:
        items = skill_plan_items(root, SKILL_DST, self.id)
        mapping = {
            "templates/copilot/agents/teach-me.agent.md": ".github/agents/teach-me.agent.md",
            "templates/copilot/copilot-instructions.md": ".github/copilot-instructions.md",
            "templates/copilot/instructions/obsidian.instructions.md": ".github/instructions/obsidian.instructions.md",
            "templates/copilot/instructions/mathjax.instructions.md": ".github/instructions/mathjax.instructions.md",
            "templates/copilot/instructions/my-notes.instructions.md": ".github/instructions/my-notes.instructions.md",
        }
        for src, dst in mapping.items():
            items.append(
                PlanItem(path=dst, kind="file", content=load_asset(root, src), template_id=src, harness=self.id)
            )
        return items


ADAPTER = CopilotAdapter()
