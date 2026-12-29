import json
from pathlib import Path
import shutil
import sys
import uuid

from PIL import Image
import pytest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from package_release import ReleaseError, package_release  # noqa: E402
from review_state import (  # noqa: E402
    approve_trials,
    close_segment_review,
    create_project,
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


def shot(shot_id, trial_role):
    return {
        "id": shot_id,
        "segment_id": "SEG",
        "narrative_role": f"读取{shot_id}",
        "time_place": "夜，渠底",
        "pov_owner": "阿禾",
        "carrier": "eyes",
        "observation": f"看见{shot_id}",
        "chosen_moment": "刚看清",
        "body_visibility": [],
        "must_see": [shot_id],
        "withheld": [],
        "continuity": {"depends_on": [], "anchors": []},
        "state_changes": [f"推进{shot_id}"],
        "scene_native_text": [],
        "caption": f"{shot_id}文案",
        "trial_role": trial_role,
        "visible_acceptance": [f"{shot_id}清晰"],
    }


def project_spec():
    shots = [shot("S02", ["ordinary", "continuity", "key_expression"]), shot("S01", "")]
    return {
        "schema_version": 7,
        "title": "倒序编号",
        "mode": "character_pov",
        "aspect_ratio": "9:16",
        "author_facts": ["事实"],
        "visible_evidence": ["证据"],
        "audience_inference": ["推断"],
        "characters": [{"id": "阿禾"}],
        "identity_evidence": [],
        "segments": [{"id": "SEG", "title": "全段", "shot_ids": ["S02", "S01"], "depends_on_segments": []}],
        "shots": shots,
        "publication": {
            "ai_fiction_notice": "AI生成，故事纯属虚构",
            "captions": {"S02": "S02文案", "S01": "S01文案"},
        },
    }


def checks():
    return {"file_ok": True, "dimensions_ok": True, "readable": True}


def build_project(runtime_dir, close_review=True):
    project_dir = runtime_dir / "project"
    project_dir.mkdir()
    create_project(project_dir, project_spec())
    for kind in ("story", "storyboard", "reference"):
        artifact = project_dir / f"{kind}.md"
        artifact.write_text(kind, encoding="utf-8")
        submit_artifact(project_dir, kind, artifact)
        approve_artifact(project_dir, kind)
    paths = {}
    for index, shot_id in enumerate(("S02", "S01"), start=1):
        path = project_dir / f"source-{shot_id}.png"
        Image.new("RGB", (900, 1600), (index * 40, 20, 20)).save(path)
        paths[shot_id] = path
    record_candidate(project_dir, "S02", paths["S02"], checks())
    contact = project_dir / "trial-contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    approve_trials(project_dir, ["S02"])
    record_candidate(project_dir, "S01", paths["S01"], checks())
    if close_review:
        open_segment_review(project_dir, "SEG")
        close_segment_review(
            project_dir,
            "SEG",
            {
                "S02": {"narrative": True, "continuity": True, "visual": True, "decision": "accept"},
                "S01": {"narrative": True, "continuity": True, "visual": True, "decision": "accept"},
            },
        )
    return project_dir


def test_release_follows_storyboard_order_and_writes_manifest(runtime_dir):
    project_dir = build_project(runtime_dir)
    output_dir = runtime_dir / "release"
    manifest = package_release(project_dir, output_dir)
    assert [item["shot_id"] for item in manifest["images"]] == ["S02", "S01"]
    assert [item["file"] for item in manifest["images"]] == ["001-S02.png", "002-S01.png"]
    assert json.loads((output_dir / "manifest.json").read_text(encoding="utf-8")) == manifest
    for item in manifest["images"]:
        with Image.open(output_dir / item["file"]) as image:
            assert image.size == (1080, 1920)


def test_release_refuses_unresolved_segment(runtime_dir):
    project_dir = build_project(runtime_dir, close_review=False)
    with pytest.raises(ReleaseError, match="unresolved segments"):
        package_release(project_dir, runtime_dir / "release")
