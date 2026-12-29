"""Pure segment review calculations."""

from __future__ import annotations


REVIEW_DIMENSIONS = ("narrative", "continuity", "visual")
TECHNICAL_CHECKS = ("file_ok", "dimensions_ok", "readable")


def technical_passes(checks: dict) -> bool:
    return all(checks.get(name) is True for name in TECHNICAL_CHECKS)


def validate_decisions(shot_ids: list[str], decisions: dict) -> list[str]:
    errors: list[str] = []
    for shot_id in shot_ids:
        decision = decisions.get(shot_id)
        if not isinstance(decision, dict):
            errors.append(f"shot {shot_id}: missing review decision")
            continue
        for dimension in REVIEW_DIMENSIONS:
            if dimension not in decision or not isinstance(decision[dimension], bool):
                errors.append(f"shot {shot_id}: missing boolean {dimension}")
        if decision.get("decision") not in {"accept", "revise"}:
            errors.append(f"shot {shot_id}: decision must be accept or revise")
        if decision.get("decision") == "accept" and any(decision.get(dimension) is not True for dimension in REVIEW_DIMENSIONS):
            errors.append(f"shot {shot_id}: accept requires all review dimensions to pass")
    extra = sorted(set(decisions) - set(shot_ids))
    if extra:
        errors.append(f"review contains shots outside segment: {', '.join(extra)}")
    return errors


def summarize_decisions(shot_ids: list[str], decisions: dict) -> dict:
    rejected = [shot_id for shot_id in shot_ids if decisions[shot_id]["decision"] == "revise"]
    return {
        "status": "approved" if not rejected else "needs_repair",
        "accepted_shots": [shot_id for shot_id in shot_ids if shot_id not in rejected],
        "repair_shots": rejected,
    }
