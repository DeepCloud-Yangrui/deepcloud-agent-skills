from pathlib import Path
import shutil
import sys
import uuid

from PIL import Image
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from review_state import (  # noqa: E402
    StateError,
    approve_artifact,
    approve_trials,
    create_project,
    record_candidate,
    submit_artifact,
    submit_trial_review,
)
from subscription_image_bridge import BridgeError, ingest_response  # noqa: E402
from transport_guard import enqueue_request  # noqa: E402


@pytest.fixture
def runtime_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def shot(shot_id, segment_id, role="", depends_on=None):
    return {
        "id": shot_id,
        "segment_id": segment_id,
        "narrative_role": shot_id,
        "time_place": "夜，渠底",
        "pov_owner": "阿禾",
        "carrier": "eyes",
        "observation": shot_id,
        "chosen_moment": "刚看清",
        "body_visibility": [],
        "must_see": [shot_id],
        "withheld": [],
        "continuity": {"depends_on": depends_on or [], "anchors": []},
        "state_changes": [shot_id],
        "scene_native_text": [],
        "caption": "",
        "trial_role": role,
        "visible_acceptance": [f"{shot_id}清晰"],
    }


def spec():
    shots = [
        shot("S01", "A", ["ordinary", "continuity", "key_expression"]),
        shot("S02", "B", depends_on=["S01"]),
        shot("S03", "C"),
    ]
    return {
        "schema_version": 7,
        "title": "渠底",
        "mode": "character_pov",
        "aspect_ratio": "9:16",
        "author_facts": ["事实"],
        "visible_evidence": ["证据"],
        "audience_inference": ["推断"],
        "characters": [{"id": "阿禾"}],
        "identity_evidence": [],
        "segments": [
            {"id": "A", "title": "开场", "shot_ids": ["S01"], "depends_on_segments": []},
            {"id": "B", "title": "依赖段", "shot_ids": ["S02"], "depends_on_segments": ["A"]},
            {"id": "C", "title": "独立段", "shot_ids": ["S03"], "depends_on_segments": []},
        ],
        "shots": shots,
    }


def approve_design(project):
    for kind in ("story", "storyboard", "reference"):
        artifact = project / f"{kind}.md"
        artifact.write_text(kind, encoding="utf-8")
        submit_artifact(project, kind, artifact)
        approve_artifact(project, kind)


def approve_trial(project, path):
    record_candidate(project, "S01", path, {})
    contact = project / "trial-contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project, contact)
    approve_trials(project, ["S01"])


def test_request_contains_project_shot_segment_dependencies_and_profile(runtime_dir):
    project = runtime_dir / "project"
    project.mkdir()
    state = create_project(project, spec())
    approve_design(project)
    request = enqueue_request(project, "S01", "精确场景提示")
    assert request["project_id"] == state["project_id"]
    assert request["shot_id"] == "S01"
    assert request["segment_id"] == "A"
    assert request["dependencies"] == []
    assert request["prompt"] == "精确场景提示"
    assert request["output_profile"] == {"aspect_ratio": "9:16", "width": 1080, "height": 1920}


def test_requests_are_collision_safe(runtime_dir):
    project = runtime_dir / "project"
    project.mkdir()
    create_project(project, spec())
    approve_design(project)
    first = enqueue_request(project, "S01", "A")
    second = enqueue_request(project, "S01", "B")
    assert first["request_id"] != second["request_id"]
    assert first["expected_output"] != second["expected_output"]


def test_transport_obeys_segment_and_anchor_dependencies(runtime_dir):
    project = runtime_dir / "project"
    project.mkdir()
    create_project(project, spec())
    approve_design(project)
    trial = project / "trial.png"
    Image.new("RGB", (900, 1600), "black").save(trial)
    approve_trial(project, trial)
    with pytest.raises(StateError, match="segment dependencies"):
        enqueue_request(project, "S02", "不能抢跑")
    assert enqueue_request(project, "S03", "独立段可以继续")["shot_id"] == "S03"


def test_response_recovery_is_project_scoped_and_preserves_request_identity(runtime_dir):
    project = runtime_dir / "project"
    project.mkdir()
    state = create_project(project, spec())
    approve_design(project)
    request = enqueue_request(project, "S01", "A")
    generated = runtime_dir / "generated.png"
    Image.new("RGB", (900, 1600), "red").save(generated)

    wrong = dict(request)
    wrong["project_id"] = "another-project"
    with pytest.raises(BridgeError, match="project mismatch"):
        ingest_response(project, wrong, generated)

    result = ingest_response(project, request, generated)
    assert result["project_id"] == state["project_id"]
    assert result["request_id"] == request["request_id"]
    assert Path(result["candidate_path"]).is_file()
    with pytest.raises(BridgeError, match="already claimed"):
        ingest_response(project, request, generated)
