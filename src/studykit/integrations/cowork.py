"""Claude Cowork adapter: CLAUDE.md folder instructions + uploadable skill zip.

Cowork loads skills from the claude.ai account (zip upload), not from local
folder discovery (research.md R2). Zip is byte-deterministic.
"""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

from studykit.core.plan import PlanItem
from studykit.core.templates import list_assets, load_asset
from studykit.integrations.claude_code import claude_md_item
from studykit.integrations.copilot import SKILL_SRC

FIXED_DATE = (1980, 1, 1, 0, 0, 0)


def build_skill_zip(root: Path) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in list_assets(SKILL_SRC):
            suffix = rel.removeprefix(SKILL_SRC + "/")
            info = zipfile.ZipInfo(f"teach-me/{suffix}", date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, load_asset(root, rel))
    return buf.getvalue()


@dataclass
class CoworkAdapter:
    id: str = "cowork"
    display_name: str = "Claude Cowork"

    def file_plan(self, root: Path) -> list[PlanItem]:
        return [
            claude_md_item(root, self.id),
            PlanItem(
                path=".studykit/dist/teach-me-skill.zip",
                kind="file",
                content=build_skill_zip(root),
                template_id="skill-zip",
                harness=self.id,
            ),
            PlanItem(
                path=".studykit/dist/README.md",
                kind="file",
                content=load_asset(root, "templates/cowork/dist-README.md"),
                template_id="templates/cowork/dist-README.md",
                harness=self.id,
            ),
        ]


ADAPTER = CoworkAdapter()
