from pathlib import Path
import shutil
import sys
import uuid

from PIL import Image
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from package_release import package_release  # noqa: E402
from review_state import (  # noqa: E402
    approve_trials,
    authorize_repairs,
    close_segment_review,
    create_project,
    load_state,
    open_segment_review,
    record_candidate,
    submit_artifact,
    approve_artifact,
    submit_trial_review,
)


@pytest.fixture
def runtime_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def shot(shot_id, segment_id, role=""):
    return {
        "id": shot_id, "segment_id": segment_id, "narrative_role": f"读取{shot_id}",
        "time_place": "夜，废渠", "pov_owner": "阿禾", "carrier": "eyes",
        "observation": f"看见{shot_id}", "chosen_moment": "刚看清", "body_visibility": [],
        "must_see": [shot_id], "withheld": [], "continuity": {"depends_on": [], "anchors": ["渠壁7"]},
        "state_changes": [shot_id], "scene_native_text": [], "caption": f"{shot_id}文案", "trial_role": role,
        "visible_acceptance": [f"{shot_id}清晰"]
    }


def spec():
    shots = [
        shot("S01", "A", ["ordinary", "continuity", "key_expression"]),
        shot("S02", "A"), shot("S03", "B"), shot("S04", "B")
    ]
    return {
        "schema_version": 7, "title": "四镜头闭环", "mode": "character_pov", "aspect_ratio": "9:16",
        "author_facts": ["姐姐失踪"], "visible_evidence": ["红鞋"], "audience_inference": ["姐姐来过"],
        "characters": [{"id": "阿禾"}], "identity_evidence": [],
        "segments": [
            {"id": "A", "title": "发现", "shot_ids": ["S01", "S02"], "depends_on_segments": []},
            {"id": "B", "title": "逼近", "shot_ids": ["S03", "S04"], "depends_on_segments": ["A"]}
        ],
        "shots": shots,
        "publication": {
            "ai_fiction_notice": "AI生成，故事纯属虚构",
            "captions": {shot["id"]: shot["caption"] for shot in shots},
        },
    }


def review(decision="accept", failed_dimension=None):
    value = {"narrative": True, "continuity": True, "visual": True, "decision": decision}
    if failed_dimension:
        value[failed_dimension] = False
    return value


def make_image(path, color):
    Image.new("RGB", (900, 1600), color).save(path)
    return path


def test_four_shot_two_segment_repair_and_release(runtime_dir):
    project = runtime_dir / "project"
    project.mkdir()
    create_project(project, spec())
    for kind in ("story", "storyboard", "reference"):
        artifact = project / f"{kind}.md"
        artifact.write_text(kind, encoding="utf-8")
        submit_artifact(project, kind, artifact)
        approve_artifact(project, kind)
    checks = {"file_ok": True, "dimensions_ok": True, "readable": True}

    record_candidate(project, "S01", make_image(project / "S01.png", "red"), checks)
    contact = project / "trial-contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project, contact)
    approve_trials(project, ["S01"])
    record_candidate(project, "S02", make_image(project / "S02.png", "blue"), checks)
    open_segment_review(project, "A")
    close_segment_review(project, "A", {"S01": review(), "S02": review()})

    record_candidate(project, "S03", make_image(project / "S03.png", "green"), checks)
    record_candidate(project, "S04", make_image(project / "S04-v1.png", "yellow"), checks)
    open_segment_review(project, "B")
    close_segment_review(project, "B", {"S03": review(), "S04": review("revise", "visual")})
    authorize_repairs(project, ["S04"])
    record_candidate(project, "S04", make_image(project / "S04-v2.png", "purple"), checks)
    open_segment_review(project, "B")
    close_segment_review(project, "B", {"S03": review(), "S04": review()})

    manifest = package_release(project, runtime_dir / "release")
    assert [item["shot_id"] for item in manifest["images"]] == ["S01", "S02", "S03", "S04"]
    assert load_state(project)["phase"] == "released"
    assert len(list((runtime_dir / "release").glob("*.png"))) == 4
