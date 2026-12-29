"""Pure policy checks for DeepCloud-WeiJiLuPian v7 storyboards."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


SCHEMA_VERSION = 7
MODES = {"character_pov", "recorded_media"}
TRIAL_ROLES = ("ordinary", "continuity", "key_expression")
REQUIRED_PROJECT_FIELDS = (
    "title",
    "mode",
    "aspect_ratio",
    "author_facts",
    "visible_evidence",
    "audience_inference",
    "characters",
    "segments",
    "shots",
)
REQUIRED_SHOT_FIELDS = (
    "id",
    "segment_id",
    "narrative_role",
    "time_place",
    "pov_owner",
    "carrier",
    "observation",
    "chosen_moment",
    "body_visibility",
    "must_see",
    "withheld",
    "continuity",
    "state_changes",
    "scene_native_text",
    "caption",
    "trial_role",
    "visible_acceptance",
)


def _empty(value: Any) -> bool:
    return value is None or value == "" or value == []


def validate_shot(shot: dict, mode: str = "character_pov") -> list[str]:
    """Return actionable violations for one storyboard shot."""

    errors: list[str] = []
    shot_id = shot.get("id") or "<unknown>"
    for field in REQUIRED_SHOT_FIELDS:
        if field not in shot:
            errors.append(f"shot {shot_id}: missing {field}")

    for field in ("id", "segment_id", "narrative_role", "time_place", "pov_owner", "observation", "chosen_moment"):
        if field in shot and _empty(shot[field]):
            errors.append(f"shot {shot_id}: {field} must be non-empty")

    if not shot.get("visible_acceptance"):
        errors.append(f"shot {shot_id}: visible_acceptance must contain visible checks")
    if not shot.get("must_see"):
        errors.append(f"shot {shot_id}: must_see must contain the main readable evidence")

    carrier = shot.get("carrier")
    if mode == "character_pov":
        if carrier != "eyes":
            errors.append(f"shot {shot_id}: character_pov requires carrier=eyes")
    elif mode == "recorded_media":
        if not isinstance(carrier, dict):
            errors.append(f"shot {shot_id}: recorded_media carrier must name device, holder, and reason")
        else:
            for field in ("device", "holder", "reason"):
                if _empty(carrier.get(field)):
                    errors.append(f"shot {shot_id}: recorded_media carrier missing {field}")
    else:
        errors.append(f"shot {shot_id}: unsupported mode {mode!r}")

    return errors


def validate_project(project: dict) -> list[str]:
    """Validate a complete v7 project without mutating it."""

    errors: list[str] = []
    if project.get("schema_version") != SCHEMA_VERSION:
        errors.append("project requires schema_version 7; use the original skill for older schemas")

    for field in REQUIRED_PROJECT_FIELDS:
        if field not in project:
            errors.append(f"project missing {field}")

    mode = project.get("mode", "character_pov")
    if mode not in MODES:
        errors.append(f"project mode must be one of {sorted(MODES)}")
    if project.get("aspect_ratio") != "9:16":
        errors.append("project aspect_ratio must be 9:16")

    for layer in ("author_facts", "visible_evidence", "audience_inference"):
        if layer in project and not isinstance(project[layer], list):
            errors.append(f"project {layer} must be a list")

    shots = project.get("shots") or []
    shot_ids = [item.get("id") for item in shots if isinstance(item, dict)]
    known_shots = {item for item in shot_ids if item}
    if len(known_shots) != len(shot_ids):
        errors.append("project shot ids must be unique and non-empty")
    for item in shots:
        if isinstance(item, dict):
            errors.extend(validate_shot(item, mode=mode))
        else:
            errors.append("project shots must contain objects")

    segments = project.get("segments") or []
    segment_ids = [item.get("id") for item in segments if isinstance(item, dict)]
    known_segments = {item for item in segment_ids if item}
    if len(known_segments) != len(segment_ids):
        errors.append("project segment ids must be unique and non-empty")

    assigned: list[str] = []
    for segment in segments:
        if not isinstance(segment, dict):
            errors.append("project segments must contain objects")
            continue
        segment_id = segment.get("id") or "<unknown>"
        local: set[str] = set()
        for shot_id in segment.get("shot_ids") or []:
            if shot_id in local:
                errors.append(f"segment {segment_id}: duplicate shot {shot_id}")
            local.add(shot_id)
            assigned.append(shot_id)
            if shot_id not in known_shots:
                errors.append(f"segment {segment_id}: unknown shot {shot_id}")
        for dependency in segment.get("depends_on_segments") or []:
            if dependency not in known_segments:
                errors.append(f"segment {segment_id}: unknown dependency {dependency}")

    for shot in shots:
        if not isinstance(shot, dict):
            continue
        shot_id = shot.get("id")
        if shot.get("segment_id") not in known_segments:
            errors.append(f"shot {shot_id}: unknown segment {shot.get('segment_id')}")
        if shot_id not in assigned:
            errors.append(f"shot {shot_id}: not assigned to a segment")
        elif assigned.count(shot_id) > 1:
            errors.append(f"shot {shot_id}: assigned to multiple segments")

    return errors


def build_identity_evidence_index(shots: list[dict]) -> dict[str, list[dict]]:
    """Group visible identity evidence by subject with shot provenance."""

    index: defaultdict[str, list[dict]] = defaultdict(list)
    for shot in shots:
        for evidence in shot.get("identity_evidence") or []:
            if not isinstance(evidence, dict) or not evidence.get("subject"):
                continue
            entry = {
                "shot_id": shot.get("id"),
                "feature": evidence.get("feature"),
                "visible_as": evidence.get("visible_as"),
            }
            index[evidence["subject"]].append(entry)
    return dict(index)


def select_trial_shots(shots: list[dict]) -> list[str]:
    """Return storyboard-order trial ids covering the three trial roles."""

    selected: list[str] = []
    covered: set[str] = set()
    for shot in shots:
        raw_roles = shot.get("trial_role")
        roles = raw_roles if isinstance(raw_roles, list) else [raw_roles]
        valid = {role for role in roles if role in TRIAL_ROLES}
        if valid and shot.get("id") not in selected:
            selected.append(shot["id"])
            covered.update(valid)
    return selected if covered == set(TRIAL_ROLES) else []
