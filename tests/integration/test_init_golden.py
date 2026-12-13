import re
import zipfile

import pytest

SKILL_FILES = [
    "SKILL.md",
    "references/platform-tooling.md",
    "scripts/course-prep-windows.ps1",
    "suggestions/teach-me-agent.md",
]

PORTABLE_FRONTMATTER_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

TREES = {
    "copilot": [
        ".studykit/state.json",
        ".studykit/tools.json",
        ".github/agents/teach-me.agent.md",
        ".github/copilot-instructions.md",
        ".github/instructions/obsidian.instructions.md",
        ".github/instructions/mathjax.instructions.md",
        ".github/instructions/my-notes.instructions.md",
        *[f".github/skills/teach-me/{f}" for f in SKILL_FILES],
    ],
    "claude-code": [
        ".studykit/state.json",
        ".studykit/tools.json",
        "CLAUDE.md",
        *[f".claude/skills/teach-me/{f}" for f in SKILL_FILES],
    ],
    "cowork": [
        ".studykit/state.json",
        ".studykit/tools.json",
        "CLAUDE.md",
        ".studykit/dist/teach-me-skill.zip",
        ".studykit/dist/README.md",
    ],
}

SKILL_DIRS = {
    "copilot": ".github/skills/teach-me",
    "claude-code": ".claude/skills/teach-me",
}


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert m, "missing frontmatter"
    keys = {}
    for line in m.group(1).splitlines():
        if line and not line.startswith((" ", "\t", "#")) and ":" in line:
            k, v = line.split(":", 1)
            keys[k.strip()] = v.strip()
    return keys


@pytest.mark.parametrize("harness", sorted(TREES))
def test_golden_tree(run_cli, workspace, harness):
    r = run_cli("init", "--harness", harness, "--non-interactive")
    assert r.returncode == 0, r.stderr
    actual = sorted(p.relative_to(workspace).as_posix() for p in workspace.rglob("*") if p.is_file())
    assert actual == sorted(TREES[harness])


@pytest.mark.parametrize("harness", sorted(SKILL_DIRS))
def test_skill_frontmatter_portable(run_cli, workspace, harness):
    assert run_cli("init", "--harness", harness, "--non-interactive").returncode == 0
    skill = (workspace / SKILL_DIRS[harness] / "SKILL.md").read_text(encoding="utf-8")
    fm = frontmatter(skill)
    assert set(fm) <= PORTABLE_FRONTMATTER_KEYS
    assert fm["name"] == "teach-me"
    assert fm["description"]
    assert len(fm["description"]) <= 1024


def test_copilot_wrapper_valid(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    wrapper = (workspace / ".github/agents/teach-me.agent.md").read_text(encoding="utf-8")
    fm = frontmatter(wrapper)
    assert fm.get("description")
    assert len(wrapper) < 30000
    assert ".github/skills/teach-me/SKILL.md" in wrapper


def test_skill_core_identical_across_harnesses(run_cli, tmp_path):
    contents = {}
    for harness, skill_dir in SKILL_DIRS.items():
        root = tmp_path / harness
        root.mkdir()
        assert run_cli("init", "--harness", harness, "--non-interactive", cwd=root).returncode == 0
        contents[harness] = {
            f: (root / skill_dir / f).read_bytes() for f in SKILL_FILES
        }
    assert contents["copilot"] == contents["claude-code"]


def test_cowork_zip_valid_and_deterministic(run_cli, tmp_path):
    zips = []
    for name in ("a", "b"):
        root = tmp_path / name
        root.mkdir()
        assert run_cli("init", "--harness", "cowork", "--non-interactive", cwd=root).returncode == 0
        zp = root / ".studykit/dist/teach-me-skill.zip"
        zips.append(zp.read_bytes())
        with zipfile.ZipFile(zp) as z:
            names = z.namelist()
            assert "teach-me/SKILL.md" in names
            for f in SKILL_FILES:
                assert f"teach-me/{f}" in names
    assert zips[0] == zips[1], "zip must be byte-deterministic"


def test_claude_md_shared_between_claude_harnesses(run_cli, tmp_path):
    a, b = tmp_path / "cc", tmp_path / "cw"
    a.mkdir(); b.mkdir()
    assert run_cli("init", "--harness", "claude-code", "--non-interactive", cwd=a).returncode == 0
    assert run_cli("init", "--harness", "cowork", "--non-interactive", cwd=b).returncode == 0
    assert (a / "CLAUDE.md").read_bytes() == (b / "CLAUDE.md").read_bytes()


def test_no_notes_files_any_harness(run_cli, tmp_path):
    for harness in TREES:
        root = tmp_path / f"n-{harness}"
        root.mkdir()
        assert run_cli("init", "--harness", harness, "--non-interactive", cwd=root).returncode == 0
        assert not list(root.rglob("*.questionnaire.md"))
        assert not [p for p in root.rglob("Module *.md")]
