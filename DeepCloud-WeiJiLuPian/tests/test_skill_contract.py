from pathlib import Path
import re


PACKAGE = Path(__file__).resolve().parents[1]
SKILL = PACKAGE / "skills" / "deepcloud-weijilupian"


def test_skill_identity_and_discovery_contract():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert re.search(r"(?m)^name: deepcloud-weijilupian$", text)
    assert re.search(r"(?m)^description: Use when ", text)

    metadata = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
    assert 'display_name: "DeepCloud-WeiJiLuPian"' in metadata
    assert "$deepcloud-weijilupian" in metadata


def test_default_contract_is_character_pov_vertical_and_segmented():
    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    workflow = (SKILL / "references" / "workflow.md").read_text(encoding="utf-8")
    story_model = (SKILL / "references" / "story-model.md").read_text(encoding="utf-8")
    combined = "\n".join((skill_text, workflow, story_model))

    assert "character_pov" in combined
    assert "9:16" in combined
    assert "1080x1920" in combined
    assert "3–5" in combined or "3-5" in combined
    assert "author_facts" in combined
    assert "visible_evidence" in combined
    assert "audience_inference" in combined
    assert "不强制" in combined and "媒介" in combined


def test_independent_package_has_attribution_and_no_original_pointer_collision():
    notice = (PACKAGE / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
    assert "POV-AI-Storytelling" in notice
    assert "CC BY-NC 4.0" in notice

    all_text = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore")
        for p in (PACKAGE / "skills").rglob("*")
        if p.is_file()
    )
    assert ".deepcloud-weijilupian-review.json" in all_text
    assert ".oh-my-folkstoryphoto-review.json" not in all_text
