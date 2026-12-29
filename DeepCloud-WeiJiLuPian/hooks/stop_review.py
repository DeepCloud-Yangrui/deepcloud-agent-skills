#!/usr/bin/env python3
"""Stop hook for active DeepCloud-WeiJiLuPian projects."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys


POINTER_NAME = ".deepcloud-weijilupian-review.json"
SAFE_PHASES = {
    "awaiting_story_approval",
    "awaiting_storyboard_approval",
    "awaiting_reference_approval",
    "awaiting_trial_approval",
    "repair_authorization",
    "released",
    "needs_user",
}
BLOCKING_PHASES = {
    "story_design",
    "storyboard_design",
    "reference_design",
    "trial_generation",
    "generation",
    "segment_review",
    "repair_generation",
    "release_ready",
}


def _inside(child: Path, parent: Path) -> bool:
    try:
        return os.path.commonpath((str(child.resolve()), str(parent.resolve()))) == str(parent.resolve())
    except ValueError:
        return False


def evaluate_stop(cwd: Path) -> dict | None:
    cwd = Path(cwd).resolve()
    pointer_path = cwd / POINTER_NAME
    if not pointer_path.is_file():
        return None
    try:
        pointer = json.loads(pointer_path.read_text(encoding="utf-8"))
        raw_state = pointer.get("state")
        if not isinstance(raw_state, str) or not raw_state:
            raise ValueError("指针缺少 state 路径")
        state_path = Path(raw_state)
        if not state_path.is_absolute():
            state_path = cwd / state_path
        if not _inside(state_path, cwd):
            raise ValueError("指针越出当前项目")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        if state.get("schema_version") != 7:
            raise ValueError("状态不是 schema v7")
        phase = state.get("phase")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {"decision": "block", "reason": f"DeepCloud-WeiJiLuPian 活动指针不可恢复：{exc}"}
    if phase in SAFE_PHASES:
        return None
    if phase in BLOCKING_PHASES:
        return {
            "decision": "block",
            "reason": f"DeepCloud-WeiJiLuPian 仍处于 {phase}；请完成当前段审、返修或发布打包。",
        }
    return {"decision": "block", "reason": f"DeepCloud-WeiJiLuPian 出现未知阶段 {phase!r}。"}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (TypeError, json.JSONDecodeError):
        return 0
    if not isinstance(event, dict) or event.get("hook_event_name") != "Stop" or event.get("stop_hook_active") is True:
        return 0
    cwd = event.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return 0
    decision = evaluate_stop(Path(cwd))
    if decision:
        print(json.dumps(decision, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
