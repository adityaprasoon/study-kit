import pytest

from studykit.core.templates import AssetError, load_asset


def test_bundled_asset_loads(workspace):
    data = load_asset(workspace, "templates/skill/teach-me/SKILL.md")
    assert b"Teach" in data


def test_project_override_wins(workspace):
    override = workspace / ".studykit" / "templates" / "skill" / "teach-me" / "SKILL.md"
    override.parent.mkdir(parents=True)
    override.write_bytes(b"OVERRIDDEN")
    assert load_asset(workspace, "templates/skill/teach-me/SKILL.md") == b"OVERRIDDEN"


def test_missing_asset_actionable_error(workspace):
    with pytest.raises(AssetError, match="no-such"):
        load_asset(workspace, "templates/no-such.md")
