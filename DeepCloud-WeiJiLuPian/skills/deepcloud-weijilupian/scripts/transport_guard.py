"""Create project-scoped image generation requests after state preflight."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import uuid

from output_profile import profile
from review_state import STATE_DIR, StateError, generation_blockers, load_state


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def enqueue_request(project_dir: Path, shot_id: str, prompt: str) -> dict:
    project_dir = Path(project_dir)
    state = load_state(project_dir)
    blockers = generation_blockers(state, shot_id)
    if blockers:
        raise StateError(blockers[0])
    if not prompt.strip():
        raise StateError("generation prompt must be non-empty")
    shot = next(item for item in state["spec"]["shots"] if item["id"] == shot_id)
    segment = next(item for item in state["spec"]["segments"] if item["id"] == shot["segment_id"])
    request_id = uuid.uuid4().hex
    expected = project_dir / STATE_DIR / "incoming" / f"{state['project_id']}-{shot_id}-{request_id}.png"
    request = {
        "schema_version": 7,
        "request_id": request_id,
        "project_id": state["project_id"],
        "shot_id": shot_id,
        "segment_id": shot["segment_id"],
        "dependencies": list(segment.get("depends_on_segments") or [])
        + list(shot.get("continuity", {}).get("depends_on") or []),
        "prompt": prompt,
        "output_profile": profile(),
        "expected_output": str(expected),
        "status": "queued",
    }
    request_file = project_dir / STATE_DIR / "requests" / f"{request_id}.json"
    request["request_file"] = str(request_file)
    _write_json(request_file, request)
    return request


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir")
    parser.add_argument("shot_id")
    parser.add_argument("prompt_file")
    args = parser.parse_args()
    prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    print(json.dumps(enqueue_request(Path(args.project_dir), args.shot_id, prompt), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
