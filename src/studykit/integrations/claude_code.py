"""Claude Code adapter: .claude/skills/teach-me/ + CLAUDE.md.

No .claude/agents/ subagent: subagents cannot ask the learner questions
(research.md R1). Skills run in the main conversation (/teach-me).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from studykit.core.plan import PlanItem
from studykit.core.templates import load_asset
from studykit.integrations.copilot import skill_plan_items

CLAUDE_MD_ASSET = "templates/claude-code/CLAUDE.md"


def claude_md_item(root: Path, harness: str) -> PlanItem:
    # Single template owner for CLAUDE.md; cowork reuses identical bytes.
    return PlanItem(
        path="CLAUDE.md",
        kind="file",
        content=load_asset(root, CLAUDE_MD_ASSET),
        template_id=CLAUDE_MD_ASSET,
        harness=harness,
    )


@dataclass
class ClaudeCodeAdapter:
    id: str = "claude-code"
    display_name: str = "Claude Code"

    def file_plan(self, root: Path) -> list[PlanItem]:
        items = skill_plan_items(root, ".claude/skills/teach-me", self.id)
        items.append(claude_md_item(root, self.id))
        return items


ADAPTER = ClaudeCodeAdapter()
