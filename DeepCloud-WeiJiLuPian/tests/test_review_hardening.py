import hashlib
from pathlib import Path
import shutil
import sys
import uuid

from PIL import Image
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "deepcloud-weijilupian" / "scripts"
HOOKS = ROOT / "hooks"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(HOOKS))

from normalize_candidate import normalize_image  # noqa: E402
from package_release import ReleaseError, package_release  # noqa: E402
from review_state import (  # noqa: E402
    StateError,
    approve_artifact,
    approve_trials,
    authorize_repairs,
    close_segment_review,
    create_project,
    load_state,
    open_segment_review,
    record_candidate,
    reopen_design,
    replace_spec,
    request_artifact_revision,
    request_trial_rerun,
    submit_artifact,
    submit_trial_review,
)
from stop_review import evaluate_stop  # noqa: E402
from transport_guard import enqueue_request  # noqa: E402


@pytest.fixture
def project_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def spec():
    shot = {
        "id": "S01", "segment_id": "A", "narrative_role": "发现红鞋", "time_place": "夜，渠底",
        "pov_owner": "阿禾", "carrier": "eyes", "observation": "看见红鞋", "chosen_moment": "刚看清",
        "body_visibility": [], "must_see": ["红鞋"], "withheld": [],
        "continuity": {"depends_on": [], "anchors": []}, "state_changes": ["确认姐姐来过"],
        "scene_native_text": [], "caption": "她的鞋在这里。",
        "trial_role": ["ordinary", "continuity", "key_expression"], "visible_acceptance": ["红鞋清晰"]
    }
    return {
        "schema_version": 7, "title": "渠底", "mode": "character_pov", "aspect_ratio": "9:16",
        "author_facts": ["姐姐失踪"], "visible_evidence": ["红鞋"], "audience_inference": ["姐姐来过"],
        "characters": [{"id": "阿禾"}], "identity_evidence": [],
        "publication": {
            "ai_fiction_notice": "AI辅助创作，故事与人物均为虚构。",
            "captions": {"S01": "她的鞋在这里。"}
        },
        "segments": [{"id": "A", "title": "开场", "shot_ids": ["S01"], "depends_on_segments": []}],
        "shots": [shot]
    }


def write_design_files(project_dir):
    files = {}
    for kind in ("story", "storyboard", "reference"):
        path = project_dir / f"{kind}.md"
        path.write_text(f"{kind} v1", encoding="utf-8")
        files[kind] = path
    return files


def approve_design(project_dir):
    files = write_design_files(project_dir)
    for kind in ("story", "storyboard", "reference"):
        submit_artifact(project_dir, kind, files[kind])
        approve_artifact(project_dir, kind)
    return files


def image(path, size=(900, 1600), color="red"):
    Image.new("RGB", size, color).save(path)
    return path


def submit_and_approve_trials(project_dir, candidate):
    record_candidate(project_dir, "S01", candidate, {})
    contact = project_dir / "trial-contact.json"
    contact.write_text('{"S01":"pass"}', encoding="utf-8")
    submit_trial_review(project_dir, contact)
    approve_trials(project_dir, ["S01"])


def review(decision="accept", failed=None):
    value = {"narrative": True, "continuity": True, "visual": True, "decision": decision}
    if failed:
        value[failed] = False
    return value


def test_design_approvals_are_ordered_hashed_and_changes_block_generation(project_dir):
    create_project(project_dir, spec())
    assert load_state(project_dir)["phase"] == "story_design"
    with pytest.raises(StateError, match="story approval"):
        record_candidate(project_dir, "S01", project_dir / "missing.png", {})

    files = approve_design(project_dir)
    state = load_state(project_dir)
    assert state["phase"] == "trial_generation"
    for kind, path in files.items():
        expected = hashlib.sha256(path.read_bytes()).hexdigest()
        assert state["approvals"][kind]["sha256"] == expected

    files["story"].write_text("story v2", encoding="utf-8")
    with pytest.raises(StateError, match="approved artifact changed: story"):
        record_candidate(project_dir, "S01", image(project_dir / "S01.png"), {})


def test_trial_generation_blocks_stop_until_contact_sheet_is_submitted(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    assert evaluate_stop(project_dir)["decision"] == "block"
    record_candidate(project_dir, "S01", image(project_dir / "S01.png"), {})
    contact = project_dir / "contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    assert load_state(project_dir)["phase"] == "awaiting_trial_approval"
    assert evaluate_stop(project_dir) is None


def test_design_revision_and_single_trial_rerun_have_recovery_paths(project_dir):
    create_project(project_dir, spec())
    story = project_dir / "story.md"
    story.write_text("story v1", encoding="utf-8")
    submit_artifact(project_dir, "story", story)
    request_artifact_revision(project_dir, "story")
    assert load_state(project_dir)["phase"] == "story_design"
    story.write_text("story v2", encoding="utf-8")
    submit_artifact(project_dir, "story", story)
    approve_artifact(project_dir, "story")
    for kind in ("storyboard", "reference"):
        artifact = project_dir / f"{kind}.md"
        artifact.write_text(kind, encoding="utf-8")
        submit_artifact(project_dir, kind, artifact)
        approve_artifact(project_dir, kind)

    first = image(project_dir / "trial-v1.png")
    record_candidate(project_dir, "S01", first, {})
    contact = project_dir / "contact-v1.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    request_trial_rerun(project_dir)
    with pytest.raises(StateError, match="new candidate"):
        submit_trial_review(project_dir, contact)

    second = image(project_dir / "trial-v2.png", color="blue")
    record_candidate(project_dir, "S01", second, {})
    contact2 = project_dir / "contact-v2.json"
    contact2.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact2)
    with pytest.raises(StateError, match="only once"):
        request_trial_rerun(project_dir)


def test_candidate_checks_are_measured_and_bound_to_hash(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    with pytest.raises(StateError, match="does not exist"):
        record_candidate(project_dir, "S01", project_dir / "missing.png", {"file_ok": True, "dimensions_ok": True, "readable": True})

    landscape = image(project_dir / "landscape.png", (1600, 900))
    with pytest.raises(StateError, match="9:16"):
        record_candidate(project_dir, "S01", landscape, {"file_ok": True, "dimensions_ok": True, "readable": True})

    portrait = image(project_dir / "portrait.png", (1000, 1600))
    digest = hashlib.sha256(portrait.read_bytes()).hexdigest()
    state = record_candidate(
        project_dir,
        "S01",
        portrait,
        {"safe_crop": {"approved": True, "source_sha256": digest, "box": [50, 0, 950, 1600]}},
    )
    candidate = state["candidates"]["S01"][-1]
    assert candidate["sha256"] == digest
    assert candidate["checks"]["dimensions_ok"] is True
    assert candidate["safe_crop"]["box"] == [50, 0, 950, 1600]


def test_normalization_requires_explicit_safe_crop_for_non_9_16(project_dir):
    source = image(project_dir / "source.png", (1000, 1600))
    with pytest.raises(ValueError, match="safe crop"):
        normalize_image(source, project_dir / "output.png")
    normalize_image(source, project_dir / "output.png", crop_box=[50, 0, 950, 1600])
    with Image.open(project_dir / "output.png") as output:
        assert output.size == (1080, 1920)


def test_repair_budget_is_consumed_once_and_terminal_states_are_locked(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    submit_and_approve_trials(project_dir, image(project_dir / "S01-v1.png"))
    open_segment_review(project_dir, "A")
    close_segment_review(project_dir, "A", {"S01": review("revise", "visual")})
    authorize_repairs(project_dir, ["S01"])
    record_candidate(project_dir, "S01", image(project_dir / "S01-v2.png", color="blue"), {})
    with pytest.raises(StateError, match="repair budget consumed"):
        record_candidate(project_dir, "S01", image(project_dir / "S01-v3.png", color="green"), {})
    open_segment_review(project_dir, "A")
    close_segment_review(project_dir, "A", {"S01": review()})
    with pytest.raises(StateError, match="approved"):
        enqueue_request(project_dir, "S01", "do not mutate")

    manifest = package_release(project_dir, project_dir / "release")
    assert manifest["ai_fiction_notice"] == "AI辅助创作，故事与人物均为虚构。"
    assert manifest["images"][0]["caption"] == "她的鞋在这里。"
    with pytest.raises(StateError, match="released"):
        record_candidate(project_dir, "S01", image(project_dir / "late.png", color="black"), {})


def test_candidate_bytes_are_rechecked_at_trial_review_and_release(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    trial = image(project_dir / "S01.png")
    record_candidate(project_dir, "S01", trial, {})
    contact = project_dir / "contact.json"
    contact.write_text("{}", encoding="utf-8")
    submit_trial_review(project_dir, contact)
    image(trial, color="blue")
    with pytest.raises(StateError, match="candidate file changed"):
        approve_trials(project_dir, ["S01"])

    image(trial, color="red")
    approve_trials(project_dir, ["S01"])
    open_segment_review(project_dir, "A")
    close_segment_review(project_dir, "A", {"S01": review()})
    image(trial, color="green")
    with pytest.raises(ReleaseError, match="candidate file changed"):
        package_release(project_dir, project_dir / "release")


def test_repair_authorization_waits_for_all_runnable_first_reviews(project_dir):
    value = spec()
    value["segments"].append({"id": "B", "title": "独立段", "shot_ids": ["S02"], "depends_on_segments": []})
    extra = dict(value["shots"][0])
    extra.update({"id": "S02", "segment_id": "B", "trial_role": [], "caption": "第二段。"})
    value["shots"].append(extra)
    value["publication"]["captions"]["S02"] = "第二段。"
    create_project(project_dir, value)
    approve_design(project_dir)
    submit_and_approve_trials(project_dir, image(project_dir / "S01.png"))
    record_candidate(project_dir, "S02", image(project_dir / "S02.png", color="blue"), {})
    open_segment_review(project_dir, "A")
    state = close_segment_review(project_dir, "A", {"S01": review("revise", "visual")})
    assert state["phase"] == "generation"
    with pytest.raises(StateError, match="first review"):
        authorize_repairs(project_dir, ["S01"])
    open_segment_review(project_dir, "B")
    close_segment_review(project_dir, "B", {"S02": review()})
    authorize_repairs(project_dir, ["S01"])


def test_approved_design_can_reopen_and_replace_storyboard(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    state = reopen_design(project_dir, "story")
    assert state["phase"] == "story_design"
    assert all(value is None for value in state["approvals"].values())
    assert state["candidates"] == {}

    story = project_dir / "story-v2.md"
    story.write_text("story v2", encoding="utf-8")
    submit_artifact(project_dir, "story", story)
    approve_artifact(project_dir, "story")
    changed = spec()
    changed["title"] = "渠底修订版"
    state = replace_spec(project_dir, changed)
    assert state["spec"]["title"] == "渠底修订版"


def test_story_owned_spec_fields_require_story_reopen(project_dir):
    create_project(project_dir, spec())
    approve_design(project_dir)
    reopen_design(project_dir, "storyboard")
    changed = spec()
    changed["author_facts"] = ["姐姐已经离开本地"]
    with pytest.raises(StateError, match="reopen story"):
        replace_spec(project_dir, changed)

    reopen_design(project_dir, "story")
    story = project_dir / "story-v2.md"
    story.write_text("姐姐已经离开本地", encoding="utf-8")
    submit_artifact(project_dir, "story", story)
    approve_artifact(project_dir, "story")
    state = replace_spec(project_dir, changed)
    assert state["spec"]["author_facts"] == ["姐姐已经离开本地"]
