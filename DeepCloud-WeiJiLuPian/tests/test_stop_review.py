import json
from pathlib import Path
import shutil
import sys
import uuid

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "deepcloud-weijilupian" / "scripts"
HOOKS = ROOT / "hooks"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(HOOKS))

from review_state import create_project, load_state, save_state, submit_artifact  # noqa: E402
from stop_review import evaluate_stop  # noqa: E402


@pytest.fixture
def runtime_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def spec():
    shot = {
        "id": "S01", "segment_id": "A", "narrative_role": "建立", "time_place": "夜，渠底",
        "pov_owner": "阿禾", "carrier": "eyes", "observation": "看见鞋", "chosen_moment": "刚看清",
        "body_visibility": [], "must_see": ["鞋"], "withheld": [],
        "continuity": {"depends_on": [], "anchors": []}, "state_changes": ["确认"],
        "scene_native_text": [], "caption": "", "trial_role": ["ordinary", "continuity", "key_expression"],
        "visible_acceptance": ["鞋清晰"]
    }
    return {
        "schema_version": 7, "title": "渠底", "mode": "character_pov", "aspect_ratio": "9:16",
        "author_facts": ["事实"], "visible_evidence": ["证据"], "audience_inference": ["推断"],
        "characters": [{"id": "阿禾"}], "identity_evidence": [],
        "segments": [{"id": "A", "title": "开场", "shot_ids": ["S01"], "depends_on_segments": []}],
        "shots": [shot]
    }


def test_no_active_pointer_allows_stop(runtime_dir):
    assert evaluate_stop(runtime_dir) is None


def test_waiting_for_user_gate_allows_stop(runtime_dir):
    create_project(runtime_dir, spec())
    story = runtime_dir / "story.md"
    story.write_text("story", encoding="utf-8")
    submit_artifact(runtime_dir, "story", story)
    assert evaluate_stop(runtime_dir) is None


@pytest.mark.parametrize("phase", ["story_design", "storyboard_design", "reference_design", "trial_generation", "generation", "segment_review", "repair_generation", "release_ready"])
def test_unfinished_work_blocks_stop(runtime_dir, phase):
    create_project(runtime_dir, spec())
    state = load_state(runtime_dir)
    state["phase"] = phase
    save_state(runtime_dir, state)
    decision = evaluate_stop(runtime_dir)
    assert decision["decision"] == "block"
    assert phase in decision["reason"]


def test_released_project_allows_stop(runtime_dir):
    create_project(runtime_dir, spec())
    state = load_state(runtime_dir)
    state["phase"] = "released"
    save_state(runtime_dir, state)
    assert evaluate_stop(runtime_dir) is None


def test_malformed_pointer_blocks_with_recovery_message(runtime_dir):
    (runtime_dir / ".deepcloud-weijilupian-review.json").write_text("{}", encoding="utf-8")
    decision = evaluate_stop(runtime_dir)
    assert decision["decision"] == "block"
    assert "指针" in decision["reason"]
