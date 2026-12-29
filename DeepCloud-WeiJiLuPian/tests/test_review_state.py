import json
from pathlib import Path
import shutil
import sys
import uuid

import pytest
from PIL import Image


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from review_state import (  # noqa: E402
    POINTER_NAME,
    StateError,
    approve_trials,
    authorize_repairs,
    close_segment_review,
    create_project,
    load_state,
    open_segment_review,
    record_candidate,
    status,
    submit_artifact,
    approve_artifact,
    submit_trial_review,
)


@pytest.fixture
def project_dir():
    """Use ordinary directories because this Windows host rejects pytest temp ACLs."""
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def shot(shot_id, segment_id, role, depends_on=None):
    return {
        "id": shot_id,
        "segment_id": segment_id,
        "narrative_role": f"读取{shot_id}",
        "time_place": "深夜，废弃引水渠",
        "pov_owner": "阿禾",
        "carrier": "eyes",
        "observation": f"看见{shot_id}的关键内容",
        "chosen_moment": "视线刚刚稳定",
        "body_visibility": [],
        "must_see": [f"证据{shot_id}"],
        "withheld": [],
        "continuity": {"depends_on": depends_on or [], "anchors": ["渠壁编号7"]},
        "state_changes": [f"状态推进到{shot_id}"],
        "scene_native_text": [],
        "caption": "",
        "trial_role": role,
        "visible_acceptance": [f"证据{shot_id}清晰"],
    }


def spec():
    shots = [
        shot("S01", "A", "ordinary"),
        shot("S02", "A", "continuity"),
        shot("S03", "A", "key_expression"),
        shot("S04", "B", "", depends_on=["S01"]),
        shot("S05", "C", ""),
    ]
    return {
        "schema_version": 7,
        "title": "渠底",
        "mode": "character_pov",
        "aspect_ratio": "9:16",
        "author_facts": ["姐姐失踪"],
        "visible_evidence": ["S01有鞋"],
        "audience_inference": ["姐姐来过"],
        "characters": [{"id": "阿禾"}],
        "identity_evidence": [],
        "segments": [
            {"id": "A", "title": "试片与开场", "shot_ids": ["S01", "S02", "S03"], "depends_on_segments": []},
            {"id": "B", "title": "依赖开场", "shot_ids": ["S04"], "depends_on_segments": ["A"]},
            {"id": "C", "title": "独立插段", "shot_ids": ["S05"], "depends_on_segments": []},
        ],
        "shots": shots,
    }


def good_checks():
    return {"file_ok": True, "dimensions_ok": True, "readable": True}


def accepted():
    return {"narrative": True, "continuity": True, "visual": True, "decision": "accept"}


def approve_design(project_dir):
    for kind in ("story", "storyboard", "reference"):
        artifact = project_dir / f"{kind}.md"
        artifact.write_text(kind, encoding="utf-8")
        submit_artifact(project_dir, kind, artifact)
        approve_artifact(project_dir, kind)


def make_image(path):
    Image.new("RGB", (900, 1600), "black").save(path)
    return path


def prepare_trials(project_dir, project_spec=None):
    create_project(project_dir, project_spec or spec())
    approve_design(project_dir)
    for shot_id in ("S01", "S02", "S03"):
        record_candidate(project_dir, shot_id, make_image(project_dir / f"{shot_id}.png"), good_checks())
    contact = project_dir / "trial-contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    approve_trials(project_dir, ["S01", "S02", "S03"])


def test_create_project_writes_v7_state_and_pointer(project_dir):
    state = create_project(project_dir, spec())
    assert state["schema_version"] == 7
    assert state["phase"] == "story_design"
    assert (project_dir / ".deepcloud-weijilupian" / "project.json").exists()
    pointer = json.loads((project_dir / POINTER_NAME).read_text(encoding="utf-8"))
    assert pointer["project_id"] == state["project_id"]


def test_old_schema_is_refused_with_original_skill_handoff(project_dir):
    (project_dir / ".deepcloud-weijilupian").mkdir()
    (project_dir / ".deepcloud-weijilupian" / "project.json").write_text('{"schema_version": 6}', encoding="utf-8")
    with pytest.raises(StateError, match="original oh-my-folkstoryphoto"):
        load_state(project_dir)


def test_trials_gate_regular_generation(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    with pytest.raises(StateError, match="trial approval"):
        record_candidate(project_dir, "S05", make_image(project_dir / "S05.png"), good_checks())

    for shot_id in ("S01", "S02", "S03"):
        record_candidate(project_dir, shot_id, make_image(project_dir / f"{shot_id}.png"), good_checks())
    contact = project_dir / "trial-contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    approve_trials(project_dir, ["S01", "S02", "S03"])
    assert status(project_dir)["phase"] == "generation"


def test_dependent_segment_waits_but_independent_segment_can_continue(project_dir):
    prepare_trials(project_dir)
    with pytest.raises(StateError, match="segment dependencies"):
        record_candidate(project_dir, "S04", make_image(project_dir / "S04.png"), good_checks())
    record_candidate(project_dir, "S05", make_image(project_dir / "S05.png"), good_checks())
    assert status(project_dir)["segments"]["C"] == "ready_for_review"


def test_hard_shot_dependency_requires_accepted_anchor(project_dir):
    value = spec()
    value["segments"][1]["depends_on_segments"] = []
    prepare_trials(project_dir, value)
    with pytest.raises(StateError, match="accepted anchor S01"):
        record_candidate(project_dir, "S04", make_image(project_dir / "S04.png"), good_checks())


def test_technical_failure_cannot_open_review(project_dir):
    prepare_trials(project_dir)
    state = load_state(project_dir)
    state["candidates"]["S02"][-1]["checks"]["readable"] = False
    from review_state import save_state
    save_state(project_dir, state)
    with pytest.raises(StateError, match="technical checks"):
        open_segment_review(project_dir, "A")


def test_review_requires_three_dimensions_and_rejected_candidate_is_not_anchor(project_dir):
    prepare_trials(project_dir)
    open_segment_review(project_dir, "A")
    incomplete = {shot_id: accepted() for shot_id in ("S01", "S02", "S03")}
    del incomplete["S02"]["continuity"]
    with pytest.raises(StateError, match="continuity"):
        close_segment_review(project_dir, "A", incomplete)

    decisions = {shot_id: accepted() for shot_id in ("S01", "S02", "S03")}
    decisions["S01"]["decision"] = "revise"
    decisions["S01"]["visual"] = False
    result = close_segment_review(project_dir, "A", decisions)
    assert result["segments"]["A"]["status"] == "needs_repair"
    assert result["candidates"]["S01"][-1]["accepted"] is False


def test_segment_approval_unblocks_dependency(project_dir):
    prepare_trials(project_dir)
    open_segment_review(project_dir, "A")
    close_segment_review(project_dir, "A", {shot_id: accepted() for shot_id in ("S01", "S02", "S03")})
    record_candidate(project_dir, "S04", make_image(project_dir / "S04.png"), good_checks())
    assert status(project_dir)["segments"]["B"] == "ready_for_review"


def test_repairs_are_aggregated_and_authorized_once(project_dir):
    prepare_trials(project_dir)
    open_segment_review(project_dir, "A")
    decisions = {shot_id: accepted() for shot_id in ("S01", "S02", "S03")}
    decisions["S02"] = {"narrative": True, "continuity": False, "visual": True, "decision": "revise"}
    close_segment_review(project_dir, "A", decisions)

    record_candidate(project_dir, "S05", make_image(project_dir / "S05.png"), good_checks())
    open_segment_review(project_dir, "C")
    close_segment_review(project_dir, "C", {"S05": accepted()})

    result = authorize_repairs(project_dir, ["S02"])
    assert result["repairs"]["authorized"] is True
    with pytest.raises(StateError, match="only once"):
        authorize_repairs(project_dir, ["S02"])


def test_status_is_compact_and_reports_blockers(project_dir):
    create_project(project_dir, spec())
    value = status(project_dir)
    assert value["phase"] == "story_design"
    assert value["trial_shots"] == ["S01", "S02", "S03"]
    assert "story approval required" in value["blockers"]
