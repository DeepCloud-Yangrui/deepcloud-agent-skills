import copy
import json
from pathlib import Path
import sys


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from pov_policy import (  # noqa: E402
    build_identity_evidence_index,
    select_trial_shots,
    validate_project,
    validate_shot,
)


def shot(shot_id="S01", segment_id="SEG01", **overrides):
    value = {
        "id": shot_id,
        "segment_id": segment_id,
        "narrative_role": "建立渠口与寻找方向",
        "time_place": "深夜，废弃引水渠入口",
        "pov_owner": "阿禾",
        "carrier": "eyes",
        "observation": "渠底泥水里有一只熟悉的红布鞋",
        "chosen_moment": "手电光刚落在鞋面",
        "body_visibility": [],
        "must_see": ["红布鞋", "渠口编号7"],
        "withheld": ["鞋的主人在哪里"],
        "continuity": {"depends_on": [], "anchors": ["渠口编号7"]},
        "state_changes": ["阿禾确认姐姐来过"],
        "scene_native_text": ["7"],
        "caption": "她的鞋在这里。",
        "trial_role": "ordinary",
        "visible_acceptance": ["红布鞋清晰可辨", "编号7位于左侧渠壁"],
        "identity_evidence": [
            {"subject": "姐姐", "feature": "红布鞋右脚鞋带缺失", "visible_as": "右鞋空鞋眼"}
        ],
    }
    value.update(overrides)
    return value


def project():
    return {
        "schema_version": 7,
        "title": "渠底",
        "mode": "character_pov",
        "aspect_ratio": "9:16",
        "author_facts": ["姐姐在渠里留下红布鞋"],
        "visible_evidence": ["S01可见红布鞋"],
        "audience_inference": ["姐姐进入了引水渠"],
        "characters": [{"id": "阿禾"}, {"id": "姐姐"}],
        "identity_evidence": [],
        "segments": [{"id": "SEG01", "title": "进入", "shot_ids": ["S01"], "depends_on_segments": []}],
        "shots": [shot()],
    }


def test_valid_character_pov_project_passes():
    assert validate_project(project()) == []


def test_truth_layers_and_supported_schema_are_required():
    value = project()
    del value["visible_evidence"]
    value["schema_version"] = 6
    errors = validate_project(value)
    assert any("schema_version 7" in error for error in errors)
    assert any("visible_evidence" in error for error in errors)


def test_character_pov_requires_eyes_but_recorded_media_requires_device_and_holder():
    errors = validate_shot(shot(carrier="phone"), mode="character_pov")
    assert any("carrier=eyes" in error for error in errors)

    recorded = shot(carrier={"device": "DV", "holder": "姐姐", "reason": "记录渠内水位"})
    assert validate_shot(recorded, mode="recorded_media") == []
    recorded["carrier"].pop("holder")
    assert any("holder" in error for error in validate_shot(recorded, mode="recorded_media"))


def test_each_shot_requires_one_reading_task_and_visible_acceptance():
    value = shot(narrative_role="", visible_acceptance=[])
    errors = validate_shot(value)
    assert any("narrative_role" in error for error in errors)
    assert any("visible_acceptance" in error for error in errors)


def test_segment_membership_rejects_unknown_duplicate_and_missing_shots():
    value = project()
    value["segments"][0]["shot_ids"] = ["S01", "S01", "S99"]
    errors = validate_project(value)
    assert any("duplicate shot S01" in error for error in errors)
    assert any("unknown shot S99" in error for error in errors)

    value = project()
    value["segments"][0]["shot_ids"] = []
    assert any("not assigned" in error for error in validate_project(value))


def test_identity_evidence_index_is_visible_and_traceable():
    second = shot(
        "S02",
        identity_evidence=[
            {"subject": "姐姐", "feature": "眉侧旧疤", "visible_as": "左眉外侧短疤"},
            {"subject": "阿禾", "feature": "左腕旧表", "visible_as": "磨损黑表带"},
        ],
    )
    index = build_identity_evidence_index([shot(), second])
    assert [entry["shot_id"] for entry in index["姐姐"]] == ["S01", "S02"]
    assert index["阿禾"][0]["visible_as"] == "磨损黑表带"


def test_trial_selection_returns_all_roles_and_deduplicates_short_projects():
    shots = [
        shot("S01", trial_role="ordinary"),
        shot("S02", trial_role="continuity"),
        shot("S03", trial_role="key_expression"),
    ]
    assert select_trial_shots(shots) == ["S01", "S02", "S03"]

    combined = [shot("S01", trial_role=["ordinary", "continuity", "key_expression"])]
    assert select_trial_shots(combined) == ["S01"]


def test_project_template_is_valid():
    template_path = SCRIPTS.parent / "assets" / "project-template.json"
    template = json.loads(template_path.read_text(encoding="utf-8"))
    assert validate_project(copy.deepcopy(template)) == []
