"""Validate and ingest a provider result for one queued request."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil

from PIL import Image

from review_state import STATE_DIR, load_state


class BridgeError(RuntimeError):
    pass


def build_worker_prompt(prompt: str, size: str = "1080x1920") -> str:
    return (
        "Call the image generation tool exactly once. Preserve the scene specification and "
        f"request a {size} portrait result. Save only the generated image.\n\n"
        "<exact-scene-specification>\n"
        f"{prompt}\n"
        "</exact-scene-specification>"
    )


def _valid_image(path: Path) -> bool:
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (OSError, ValueError):
        return False


def _write_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def ingest_response(project_dir: Path, response: dict, image_path: Path) -> dict:
    project_dir = Path(project_dir)
    image_path = Path(image_path)
    state = load_state(project_dir)
    if response.get("project_id") != state["project_id"]:
        raise BridgeError("project mismatch; refusing cross-project recovery")
    request_id = response.get("request_id")
    request_file = project_dir / STATE_DIR / "requests" / f"{request_id}.json"
    if not request_file.is_file():
        raise BridgeError(f"unknown request {request_id}")
    stored = json.loads(request_file.read_text(encoding="utf-8"))
    if stored.get("status") == "claimed":
        raise BridgeError(f"request {request_id} already claimed")
    for field in ("project_id", "shot_id", "segment_id"):
        if response.get(field) != stored.get(field):
            raise BridgeError(f"response {field} does not match request")
    if not _valid_image(image_path):
        raise BridgeError(f"provider result is not a readable image: {image_path}")
    suffix = image_path.suffix.lower() if image_path.suffix.lower() in {".png", ".jpg", ".jpeg"} else ".png"
    candidate = project_dir / STATE_DIR / "recovered" / f"{state['project_id']}-{stored['shot_id']}-{request_id}{suffix}"
    candidate.parent.mkdir(parents=True, exist_ok=True)
    if candidate.exists():
        raise BridgeError(f"candidate collision: {candidate}")
    shutil.copy2(image_path, candidate)
    stored.update({"status": "claimed", "candidate_path": str(candidate), "claimed_from": str(image_path)})
    _write_json(request_file, stored)
    return {
        "project_id": state["project_id"],
        "request_id": request_id,
        "shot_id": stored["shot_id"],
        "candidate_path": str(candidate),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir")
    parser.add_argument("response_json")
    parser.add_argument("image")
    args = parser.parse_args()
    response = json.loads(Path(args.response_json).read_text(encoding="utf-8"))
    print(json.dumps(ingest_response(Path(args.project_dir), response, Path(args.image)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
