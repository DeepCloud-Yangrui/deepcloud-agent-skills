"""Persistent v7 approvals, candidates, segment review, and repair state."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import uuid

from PIL import Image, ImageOps

from pov_policy import select_trial_shots, validate_project
from segment_review import summarize_decisions, technical_passes, validate_decisions


STATE_DIR = ".deepcloud-weijilupian"
STATE_FILE = "project.json"
POINTER_NAME = ".deepcloud-weijilupian-review.json"
APPROVAL_FLOW = {
    "story": ("story_design", "awaiting_story_approval", "storyboard_design"),
    "storyboard": ("storyboard_design", "awaiting_storyboard_approval", "reference_design"),
    "reference": ("reference_design", "awaiting_reference_approval", "trial_generation"),
}


class StateError(RuntimeError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _state_path(project_dir: Path) -> Path:
    return Path(project_dir) / STATE_DIR / STATE_FILE


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _spec_sha256(spec: dict) -> str:
    encoded = json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _story_basis_sha256(spec: dict) -> str:
    fields = (
        "title",
        "mode",
        "author_facts",
        "visible_evidence",
        "audience_inference",
        "characters",
        "identity_evidence",
    )
    basis = {field: spec.get(field) for field in fields}
    return _spec_sha256(basis)


def _inside_project(project_dir: Path, path: Path) -> Path:
    project = Path(project_dir).resolve()
    resolved = Path(path).expanduser().resolve()
    try:
        resolved.relative_to(project)
    except ValueError as exc:
        raise StateError(f"artifact must stay inside project: {resolved}") from exc
    return resolved


def _atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def save_state(project_dir: Path, state: dict) -> dict:
    state["updated_at"] = _now()
    _atomic_json(_state_path(project_dir), state)
    return state


def load_state(project_dir: Path) -> dict:
    path = _state_path(project_dir)
    if not path.exists():
        raise StateError(f"no DeepCloud-WeiJiLuPian project at {Path(project_dir)}")
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema_version") != 7:
        raise StateError("this project is not schema v7; open it with the original oh-my-folkstoryphoto skill")
    return state


def _segments_by_id(state: dict) -> dict[str, dict]:
    return {item["id"]: item for item in state["spec"]["segments"]}


def _shots_by_id(state: dict) -> dict[str, dict]:
    return {item["id"]: item for item in state["spec"]["shots"]}


def _latest_candidate(state: dict, shot_id: str) -> dict | None:
    versions = state["candidates"].get(shot_id) or []
    return versions[-1] if versions else None


def _refresh_segment_readiness(state: dict, segment_id: str) -> None:
    segment = _segments_by_id(state)[segment_id]
    runtime = state["segments"][segment_id]
    if runtime["status"] in {"under_review", "approved", "needs_repair", "needs_user"}:
        return
    latest = [_latest_candidate(state, shot_id) for shot_id in segment["shot_ids"]]
    if all(candidate and technical_passes(candidate["checks"]) for candidate in latest):
        runtime["status"] = "ready_for_review"


def _trial_state(spec: dict) -> dict:
    trials = select_trial_shots(spec["shots"])
    if not trials:
        raise StateError("storyboard must cover ordinary, continuity, and key_expression trial roles")
    return {
        "shot_ids": trials,
        "review_artifact": None,
        "candidate_hashes": {},
        "rerun_from_hashes": {},
        "reruns_used": 0,
        "approved": False,
        "approved_at": None,
    }


def _reset_production(state: dict, spec: dict) -> None:
    state["trials"] = _trial_state(spec)
    state["segments"] = {item["id"]: {"status": "pending", "reviews": []} for item in spec["segments"]}
    state["candidates"] = {}
    state["repairs"] = {"authorized": False, "shot_ids": [], "used": {}, "authorized_at": None}
    state.pop("release_manifest", None)


def create_project(project_dir: Path, spec: dict) -> dict:
    project_dir = Path(project_dir)
    if _state_path(project_dir).exists():
        raise StateError("project already exists")
    errors = validate_project(spec)
    if errors:
        raise StateError("invalid v7 project: " + "; ".join(errors))
    state = {
        "schema_version": 7,
        "project_id": uuid.uuid4().hex,
        "created_at": _now(),
        "updated_at": _now(),
        "phase": "story_design",
        "spec": spec,
        "approvals": {kind: None for kind in APPROVAL_FLOW},
        "design_revision": {"story_reopened": False},
        "trials": _trial_state(spec),
        "segments": {item["id"]: {"status": "pending", "reviews": []} for item in spec["segments"]},
        "candidates": {},
        "repairs": {"authorized": False, "shot_ids": [], "used": {}, "authorized_at": None},
    }
    save_state(project_dir, state)
    _atomic_json(project_dir / POINTER_NAME, {"schema_version": 7, "project_id": state["project_id"], "state": str(_state_path(project_dir).resolve())})
    return state


def submit_artifact(project_dir: Path, kind: str, path: Path) -> dict:
    state = load_state(project_dir)
    if kind not in APPROVAL_FLOW:
        raise StateError(f"unknown approval artifact {kind!r}")
    design_phase, awaiting_phase, _ = APPROVAL_FLOW[kind]
    if state["phase"] != design_phase:
        raise StateError(f"{kind} can be submitted only from {design_phase}")
    artifact = _inside_project(project_dir, path)
    if not artifact.is_file():
        raise StateError(f"{kind} artifact does not exist: {artifact}")
    state["approvals"][kind] = {"path": str(artifact), "submitted_sha256": _sha256(artifact), "sha256": None, "submitted_at": _now(), "approved_at": None}
    state["phase"] = awaiting_phase
    return save_state(project_dir, state)


def approve_artifact(project_dir: Path, kind: str) -> dict:
    state = load_state(project_dir)
    if kind not in APPROVAL_FLOW:
        raise StateError(f"unknown approval artifact {kind!r}")
    _, awaiting_phase, next_phase = APPROVAL_FLOW[kind]
    if state["phase"] != awaiting_phase:
        raise StateError(f"{kind} approval requires phase {awaiting_phase}")
    record = state["approvals"].get(kind)
    if not record:
        raise StateError(f"{kind} has not been submitted")
    path = Path(record["path"])
    current = _sha256(path) if path.is_file() else None
    if current != record["submitted_sha256"]:
        raise StateError(f"{kind} artifact changed after submission")
    record.update({"sha256": current, "approved_at": _now()})
    if kind == "story":
        record["story_basis_sha256"] = _story_basis_sha256(state["spec"])
    elif kind == "storyboard":
        record["spec_sha256"] = _spec_sha256(state["spec"])
        state.setdefault("design_revision", {})["story_reopened"] = False
    state["phase"] = next_phase
    return save_state(project_dir, state)


def request_artifact_revision(project_dir: Path, kind: str) -> dict:
    state = load_state(project_dir)
    if kind not in APPROVAL_FLOW:
        raise StateError(f"unknown approval artifact {kind!r}")
    design_phase, awaiting_phase, _ = APPROVAL_FLOW[kind]
    if state["phase"] != awaiting_phase:
        raise StateError(f"{kind} revision requires phase {awaiting_phase}")
    state["approvals"][kind] = None
    state["phase"] = design_phase
    return save_state(project_dir, state)


def reopen_design(project_dir: Path, kind: str) -> dict:
    state = load_state(project_dir)
    if kind not in APPROVAL_FLOW:
        raise StateError(f"unknown approval artifact {kind!r}")
    record = state.get("approvals", {}).get(kind)
    if not record or not record.get("approved_at"):
        raise StateError(f"{kind} is not approved and cannot be reopened")
    kinds = list(APPROVAL_FLOW)
    start = kinds.index(kind)
    for downstream in kinds[start:]:
        state["approvals"][downstream] = None
    _reset_production(state, state["spec"])
    if kind == "story":
        state.setdefault("design_revision", {})["story_reopened"] = True
    state["phase"] = APPROVAL_FLOW[kind][0]
    return save_state(project_dir, state)


def replace_spec(project_dir: Path, spec: dict) -> dict:
    state = load_state(project_dir)
    if state["phase"] != "storyboard_design":
        raise StateError("storyboard spec can be replaced only during storyboard_design")
    errors = validate_project(spec)
    if errors:
        raise StateError("invalid v7 project: " + "; ".join(errors))
    story_record = state.get("approvals", {}).get("story") or {}
    previous_basis = story_record.get("story_basis_sha256")
    new_basis = _story_basis_sha256(spec)
    story_reopened = state.get("design_revision", {}).get("story_reopened") is True
    if previous_basis != new_basis and not story_reopened:
        raise StateError("story-owned fields changed; reopen story before replacing the storyboard spec")
    if story_reopened:
        story_record["story_basis_sha256"] = new_basis
        state.setdefault("design_revision", {})["story_reopened"] = False
    state["spec"] = spec
    state["approvals"]["storyboard"] = None
    state["approvals"]["reference"] = None
    _reset_production(state, spec)
    return save_state(project_dir, state)


def approval_errors(state: dict) -> list[str]:
    errors: list[str] = []
    for kind in ("story", "storyboard", "reference"):
        record = state.get("approvals", {}).get(kind)
        if not record or not record.get("approved_at"):
            errors.append(f"{kind} approval required")
            continue
        path = Path(record["path"])
        current = _sha256(path) if path.is_file() else None
        if current != record.get("sha256"):
            errors.append(f"approved artifact changed: {kind}")
        if kind == "story" and record.get("story_basis_sha256") != _story_basis_sha256(state["spec"]):
            errors.append("approved artifact changed: story-owned spec")
        if kind == "storyboard" and record.get("spec_sha256") != _spec_sha256(state["spec"]):
            errors.append("approved artifact changed: storyboard spec")
    return errors


def _segment_dependencies_approved(state: dict, segment: dict) -> bool:
    return all(state["segments"][item]["status"] == "approved" for item in segment.get("depends_on_segments") or [])


def generation_blockers(state: dict, shot_id: str) -> list[str]:
    shots = _shots_by_id(state)
    if shot_id not in shots:
        return [f"unknown shot {shot_id}"]
    if state["phase"] == "released":
        return ["project is released; reopen design before generating"]
    blockers = approval_errors(state)
    if blockers:
        return blockers
    shot = shots[shot_id]
    runtime = state["segments"][shot["segment_id"]]
    is_trial = shot_id in state["trials"]["shot_ids"] and not state["trials"]["approved"]
    is_repair = shot_id in state["repairs"]["shot_ids"]
    if is_trial:
        return [] if state["phase"] == "trial_generation" else ["trial generation is not active"]
    if not state["trials"]["approved"]:
        return ["regular generation waits for trial approval"]
    if runtime["status"] == "approved":
        return [f"segment {shot['segment_id']} is approved; reopen design before generating"]
    if is_repair and state["repairs"]["used"].get(shot_id):
        return [f"shot {shot_id} repair budget consumed"]
    if state["phase"] in {"awaiting_trial_approval", "release_ready", "needs_user"}:
        return [f"generation is closed while project is {state['phase']}"]
    if runtime["status"] in {"ready_for_review", "under_review", "needs_user"}:
        return [f"segment {shot['segment_id']} is {runtime['status']}"]
    if runtime["status"] == "needs_repair":
        if not (state["repairs"]["authorized"] and is_repair):
            return [f"shot {shot_id} repair is not authorized"]
    segment = _segments_by_id(state)[shot["segment_id"]]
    if not is_repair and not _segment_dependencies_approved(state, segment):
        blockers.append(f"shot {shot_id} waits for segment dependencies")
    for dependency in shot.get("continuity", {}).get("depends_on") or []:
        candidate = _latest_candidate(state, dependency)
        if not candidate or candidate.get("accepted") is not True:
            blockers.append(f"shot {shot_id} waits for accepted anchor {dependency}")
    return blockers


def _measure_candidate(path: Path, requested_checks: dict) -> tuple[dict, str, dict | None]:
    if not path.is_file():
        raise StateError(f"candidate does not exist: {path}")
    digest = _sha256(path)
    try:
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened)
            image.load()
            width, height = image.size
    except (OSError, ValueError) as exc:
        raise StateError(f"candidate is not a readable image: {path}") from exc
    exact = width * 16 == height * 9
    safe_crop = requested_checks.get("safe_crop")
    if not exact:
        if width >= height:
            raise StateError(f"candidate must be 9:16 portrait; landscape cannot be normalized safely: {width}x{height}")
        if not isinstance(safe_crop, dict) or safe_crop.get("approved") is not True:
            raise StateError(f"candidate must be 9:16 or include an approved safe_crop: {width}x{height}")
        if safe_crop.get("source_sha256") != digest:
            raise StateError("safe_crop source_sha256 does not match candidate")
        box = safe_crop.get("box")
        if not isinstance(box, list) or len(box) != 4 or not all(isinstance(value, int) for value in box):
            raise StateError("safe_crop box must contain four integers")
        left, top, right, bottom = box
        if not (0 <= left < right <= width and 0 <= top < bottom <= height):
            raise StateError("safe_crop box lies outside candidate")
        if (right - left) * 16 != (bottom - top) * 9:
            raise StateError("safe_crop box must use 9:16 ratio")
    checks = {"file_ok": True, "dimensions_ok": True, "readable": True, "width": width, "height": height}
    return checks, digest, safe_crop if not exact else None


def assert_candidate_integrity(candidate: dict, label: str = "candidate") -> Path:
    path = Path(candidate.get("path", ""))
    try:
        measured, digest, safe_crop = _measure_candidate(path, {"safe_crop": candidate.get("safe_crop")})
    except StateError as exc:
        raise StateError(f"{label} integrity failed: {exc}") from exc
    if digest != candidate.get("sha256"):
        raise StateError(f"{label} candidate file changed after it was recorded")
    stored = candidate.get("checks") or {}
    if (measured["width"], measured["height"]) != (stored.get("width"), stored.get("height")):
        raise StateError(f"{label} candidate dimensions changed after it was recorded")
    if safe_crop != candidate.get("safe_crop"):
        raise StateError(f"{label} safe crop no longer matches the candidate")
    return path


def record_candidate(project_dir: Path, shot_id: str, path: Path, checks: dict) -> dict:
    state = load_state(project_dir)
    shots = _shots_by_id(state)
    if shot_id not in shots:
        raise StateError(f"unknown shot {shot_id}")
    blockers = generation_blockers(state, shot_id)
    if blockers:
        raise StateError(blockers[0])
    path = _inside_project(project_dir, path)
    measured, digest, safe_crop = _measure_candidate(path, checks)
    shot = shots[shot_id]
    runtime = state["segments"][shot["segment_id"]]
    is_repair = runtime["status"] == "needs_repair" and shot_id in state["repairs"]["shot_ids"]
    if is_repair:
        state["repairs"]["used"][shot_id] = True
        runtime["status"] = "pending"
    versions = state["candidates"].setdefault(shot_id, [])
    versions.append({
        "version": len(versions) + 1, "path": str(path), "sha256": digest,
        "checks": measured, "safe_crop": safe_crop, "accepted": False,
        "repair": is_repair, "recorded_at": _now(),
    })
    _refresh_segment_readiness(state, shot["segment_id"])
    return save_state(project_dir, state)


def submit_trial_review(project_dir: Path, contact_sheet: Path) -> dict:
    state = load_state(project_dir)
    if state["phase"] != "trial_generation":
        raise StateError("trial review can be submitted only after reference approval")
    errors = approval_errors(state)
    if errors:
        raise StateError(errors[0])
    hashes: dict[str, str] = {}
    for shot_id in state["trials"]["shot_ids"]:
        candidate = _latest_candidate(state, shot_id)
        if not candidate or not technical_passes(candidate["checks"]):
            raise StateError(f"trial {shot_id} has no technically valid candidate")
        assert_candidate_integrity(candidate, f"trial {shot_id}")
        hashes[shot_id] = candidate["sha256"]
    previous = state["trials"].get("rerun_from_hashes") or {}
    unchanged = [shot_id for shot_id, digest in hashes.items() if previous.get(shot_id) == digest]
    if unchanged:
        raise StateError("trial rerun requires a new candidate for: " + ", ".join(unchanged))
    path = _inside_project(project_dir, contact_sheet)
    if not path.is_file():
        raise StateError(f"trial contact sheet does not exist: {path}")
    state["trials"]["review_artifact"] = {"path": str(path), "sha256": _sha256(path), "submitted_at": _now()}
    state["trials"]["candidate_hashes"] = hashes
    state["phase"] = "awaiting_trial_approval"
    return save_state(project_dir, state)


def request_trial_rerun(project_dir: Path) -> dict:
    state = load_state(project_dir)
    if state["phase"] != "awaiting_trial_approval":
        raise StateError("trial rerun requires a submitted trial contact sheet")
    if state["trials"].get("reruns_used", 0) >= 1:
        raise StateError("trial rerun may be requested only once")
    state["trials"]["rerun_from_hashes"] = dict(state["trials"]["candidate_hashes"])
    state["trials"]["candidate_hashes"] = {}
    state["trials"]["review_artifact"] = None
    state["trials"]["reruns_used"] = 1
    state["phase"] = "trial_generation"
    return save_state(project_dir, state)


def approve_trials(project_dir: Path, shot_ids: list[str]) -> dict:
    state = load_state(project_dir)
    expected = state["trials"]["shot_ids"]
    if state["phase"] != "awaiting_trial_approval":
        raise StateError("trial approval requires a submitted trial contact sheet")
    if set(shot_ids) != set(expected):
        raise StateError(f"trial approval must include exactly: {', '.join(expected)}")
    artifact = state["trials"].get("review_artifact") or {}
    artifact_path = Path(artifact.get("path", ""))
    if not artifact_path.is_file() or _sha256(artifact_path) != artifact.get("sha256"):
        raise StateError("trial contact sheet changed after submission")
    for shot_id in expected:
        candidate = _latest_candidate(state, shot_id)
        if candidate:
            assert_candidate_integrity(candidate, f"trial {shot_id}")
        if not candidate or candidate.get("sha256") != state["trials"]["candidate_hashes"].get(shot_id):
            raise StateError(f"trial {shot_id} changed after contact sheet submission")
        candidate["trial_approved"] = True
    state["trials"].update({"approved": True, "approved_at": _now()})
    state["phase"] = "generation"
    for segment_id in state["segments"]:
        _refresh_segment_readiness(state, segment_id)
    return save_state(project_dir, state)


def open_segment_review(project_dir: Path, segment_id: str) -> dict:
    state = load_state(project_dir)
    errors = approval_errors(state)
    if errors:
        raise StateError(errors[0])
    if segment_id not in state["segments"]:
        raise StateError(f"unknown segment {segment_id}")
    runtime = state["segments"][segment_id]
    segment = _segments_by_id(state)[segment_id]
    invalid = [shot_id for shot_id in segment["shot_ids"] if not _latest_candidate(state, shot_id) or not technical_passes(_latest_candidate(state, shot_id)["checks"])]
    if invalid:
        raise StateError("segment cannot enter review until all technical checks pass: " + ", ".join(invalid))
    for shot_id in segment["shot_ids"]:
        assert_candidate_integrity(_latest_candidate(state, shot_id), f"shot {shot_id}")
    if runtime["status"] != "ready_for_review":
        raise StateError(f"segment {segment_id} is {runtime['status']}, not ready_for_review")
    runtime["status"] = "under_review"
    state["phase"] = "segment_review"
    return save_state(project_dir, state)


def _has_runnable_independent_segment(state: dict) -> bool:
    return any(
        state["segments"][segment["id"]]["status"] in {"pending", "ready_for_review", "under_review"}
        and _segment_dependencies_approved(state, segment)
        for segment in state["spec"]["segments"]
    )


def close_segment_review(project_dir: Path, segment_id: str, decisions: dict) -> dict:
    state = load_state(project_dir)
    if state["segments"].get(segment_id, {}).get("status") != "under_review":
        raise StateError(f"segment {segment_id} is not under review")
    shot_ids = _segments_by_id(state)[segment_id]["shot_ids"]
    for shot_id in shot_ids:
        assert_candidate_integrity(_latest_candidate(state, shot_id), f"shot {shot_id}")
    errors = validate_decisions(shot_ids, decisions)
    if errors:
        raise StateError("invalid review: " + "; ".join(errors))
    summary = summarize_decisions(shot_ids, decisions)
    repaired_failure = any(shot_id in summary["repair_shots"] and _latest_candidate(state, shot_id).get("repair") for shot_id in shot_ids)
    runtime = state["segments"][segment_id]
    runtime["status"] = "needs_user" if repaired_failure else summary["status"]
    runtime["reviews"].append({"at": _now(), "decisions": decisions})
    for shot_id in shot_ids:
        _latest_candidate(state, shot_id)["accepted"] = shot_id in summary["accepted_shots"]
    if repaired_failure:
        state["phase"] = "needs_user"
    elif summary["repair_shots"]:
        state["phase"] = "generation" if _has_runnable_independent_segment(state) else "repair_authorization"
    else:
        state["phase"] = "generation"
    if all(item["status"] == "approved" for item in state["segments"].values()):
        state["phase"] = "release_ready"
    return save_state(project_dir, state)


def authorize_repairs(project_dir: Path, shot_ids: list[str]) -> dict:
    state = load_state(project_dir)
    if state["repairs"]["authorized"]:
        raise StateError("repairs may be authorized only once")
    if _has_runnable_independent_segment(state):
        raise StateError("repair authorization waits for every runnable segment's first review")
    required: list[str] = []
    for runtime in state["segments"].values():
        if runtime["status"] == "needs_repair":
            latest_review = runtime["reviews"][-1]["decisions"]
            required.extend(shot_id for shot_id, decision in latest_review.items() if decision["decision"] == "revise")
    if not required:
        raise StateError("no repairs require authorization")
    if set(shot_ids) != set(required):
        raise StateError("repair authorization must aggregate every rejected shot: " + ", ".join(required))
    state["repairs"].update({"authorized": True, "shot_ids": required, "used": {shot_id: False for shot_id in required}, "authorized_at": _now()})
    state["phase"] = "repair_generation"
    return save_state(project_dir, state)


def status(project_dir: Path) -> dict:
    state = load_state(project_dir)
    blockers = approval_errors(state)
    if not state["trials"]["approved"]:
        blockers.append("trial approval")
    if any(item["status"] == "needs_repair" for item in state["segments"].values()) and not state["repairs"]["authorized"]:
        blockers.append("repair authorization")
    if any(item["status"] != "approved" for item in state["segments"].values()):
        blockers.append("open segment reviews")
    return {
        "schema_version": 7, "project_id": state["project_id"], "phase": state["phase"],
        "trial_shots": state["trials"]["shot_ids"],
        "segments": {key: value["status"] for key, value in state["segments"].items()},
        "blockers": blockers,
    }


def _read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create"); create.add_argument("project_dir"); create.add_argument("spec")
    submit = sub.add_parser("submit-artifact"); submit.add_argument("project_dir"); submit.add_argument("kind"); submit.add_argument("path")
    approve = sub.add_parser("approve-artifact"); approve.add_argument("project_dir"); approve.add_argument("kind")
    revise = sub.add_parser("request-artifact-revision"); revise.add_argument("project_dir"); revise.add_argument("kind")
    reopen = sub.add_parser("reopen-design"); reopen.add_argument("project_dir"); reopen.add_argument("kind")
    replace = sub.add_parser("replace-spec"); replace.add_argument("project_dir"); replace.add_argument("spec")
    candidate = sub.add_parser("record-candidate"); candidate.add_argument("project_dir"); candidate.add_argument("shot_id"); candidate.add_argument("path"); candidate.add_argument("checks")
    trial_review = sub.add_parser("submit-trial-review"); trial_review.add_argument("project_dir"); trial_review.add_argument("contact_sheet")
    trial_rerun = sub.add_parser("request-trial-rerun"); trial_rerun.add_argument("project_dir")
    trials = sub.add_parser("approve-trials"); trials.add_argument("project_dir"); trials.add_argument("shot_ids", nargs="+")
    opening = sub.add_parser("open-review"); opening.add_argument("project_dir"); opening.add_argument("segment_id")
    closing = sub.add_parser("close-review"); closing.add_argument("project_dir"); closing.add_argument("segment_id"); closing.add_argument("decisions")
    repairs = sub.add_parser("authorize-repairs"); repairs.add_argument("project_dir"); repairs.add_argument("shot_ids", nargs="+")
    show = sub.add_parser("status"); show.add_argument("project_dir")
    args = parser.parse_args()
    if args.command == "create": result = create_project(Path(args.project_dir), _read_json(args.spec))
    elif args.command == "submit-artifact": result = submit_artifact(Path(args.project_dir), args.kind, Path(args.path))
    elif args.command == "approve-artifact": result = approve_artifact(Path(args.project_dir), args.kind)
    elif args.command == "request-artifact-revision": result = request_artifact_revision(Path(args.project_dir), args.kind)
    elif args.command == "reopen-design": result = reopen_design(Path(args.project_dir), args.kind)
    elif args.command == "replace-spec": result = replace_spec(Path(args.project_dir), _read_json(args.spec))
    elif args.command == "record-candidate": result = record_candidate(Path(args.project_dir), args.shot_id, Path(args.path), _read_json(args.checks))
    elif args.command == "submit-trial-review": result = submit_trial_review(Path(args.project_dir), Path(args.contact_sheet))
    elif args.command == "request-trial-rerun": result = request_trial_rerun(Path(args.project_dir))
    elif args.command == "approve-trials": result = approve_trials(Path(args.project_dir), args.shot_ids)
    elif args.command == "open-review": result = open_segment_review(Path(args.project_dir), args.segment_id)
    elif args.command == "close-review": result = close_segment_review(Path(args.project_dir), args.segment_id, _read_json(args.decisions))
    elif args.command == "authorize-repairs": result = authorize_repairs(Path(args.project_dir), args.shot_ids)
    else: result = status(Path(args.project_dir))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
