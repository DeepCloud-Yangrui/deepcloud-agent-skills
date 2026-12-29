"""Package accepted v7 candidates in storyboard order."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from normalize_candidate import normalize_image
from output_profile import profile
from review_state import StateError, approval_errors, assert_candidate_integrity, load_state, save_state


class ReleaseError(RuntimeError):
    pass


def package_release(project_dir: Path, output_dir: Path) -> dict:
    project_dir = Path(project_dir)
    output_dir = Path(output_dir)
    state = load_state(project_dir)
    approvals = approval_errors(state)
    if approvals:
        raise ReleaseError("invalid approvals: " + "; ".join(approvals))
    unresolved = [segment_id for segment_id, runtime in state["segments"].items() if runtime["status"] != "approved"]
    if unresolved:
        raise ReleaseError("unresolved segments: " + ", ".join(unresolved))

    publication = state["spec"].get("publication") or {}
    notice = publication.get("ai_fiction_notice")
    captions = publication.get("captions")
    if not isinstance(notice, str) or not notice.strip() or "AI" not in notice or "虚构" not in notice:
        raise ReleaseError("publication requires an AI/虚构声明")
    if not isinstance(captions, dict):
        raise ReleaseError("publication captions must be a shot-id mapping")
    images: list[dict] = []
    selected: list[tuple[str, Path, dict, str, list[str]]] = []
    for shot in state["spec"]["shots"]:
        shot_id = shot["id"]
        versions = state["candidates"].get(shot_id) or []
        candidate = versions[-1] if versions else None
        if not candidate or candidate.get("accepted") is not True:
            raise ReleaseError(f"shot {shot_id} has no accepted candidate")
        try:
            source = assert_candidate_integrity(candidate, f"shot {shot_id}")
        except StateError as exc:
            raise ReleaseError(str(exc)) from exc
        caption = captions.get(shot_id)
        if not isinstance(caption, str) or not caption.strip() or len(caption) > 48:
            raise ReleaseError(f"shot {shot_id} caption must contain 1-48 visible characters")
        if caption != shot.get("caption"):
            raise ReleaseError(f"shot {shot_id} caption is not synchronized with storyboard")
        selected.append((shot_id, source, candidate, caption, shot.get("visible_acceptance") or []))

    if output_dir.exists() and any(output_dir.iterdir()):
        raise ReleaseError(f"release directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    for index, (shot_id, source, candidate, caption, visible_acceptance) in enumerate(selected, start=1):
        filename = f"{index:03d}-{shot_id}.png"
        safe_crop = candidate.get("safe_crop") or {}
        normalize_image(source, output_dir / filename, crop_box=safe_crop.get("box"))
        images.append({
            "index": index,
            "shot_id": shot_id,
            "file": filename,
            "source": str(source),
            "source_sha256": candidate.get("sha256"),
            "caption": caption,
            "visible_acceptance": visible_acceptance,
            "safe_crop": candidate.get("safe_crop"),
        })

    manifest = {
        "schema_version": 7,
        "project_id": state["project_id"],
        "title": state["spec"]["title"],
        "ai_fiction_notice": notice,
        "output_profile": profile(),
        "images": images,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    state["phase"] = "released"
    state["release_manifest"] = str((output_dir / "manifest.json").resolve())
    save_state(project_dir, state)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir")
    parser.add_argument("output_dir")
    args = parser.parse_args()
    manifest = package_release(Path(args.project_dir), Path(args.output_dir))
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
