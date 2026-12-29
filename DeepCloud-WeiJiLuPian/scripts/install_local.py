#!/usr/bin/env python3
"""Install DeepCloud-WeiJiLuPian as a Codex skill or local plugin."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil


SKILL_ID = "deepcloud-weijilupian"
DISPLAY_NAME = "DeepCloud-WeiJiLuPian"
PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SKILL_SOURCE = PACKAGE_ROOT / "skills" / SKILL_ID


class InstallError(RuntimeError):
    pass


def _destination(target: Path, mode: str) -> Path:
    target = Path(target).expanduser().resolve()
    if mode == "skill":
        return target / "skills" / SKILL_ID
    if mode == "plugin":
        return target / "plugins" / SKILL_ID
    raise InstallError(f"unsupported install mode {mode!r}")


def plan_install(target: Path, mode: str = "plugin") -> dict:
    destination = _destination(target, mode)
    return {
        "mode": mode,
        "skill_id": SKILL_ID,
        "display_name": DISPLAY_NAME,
        "source": str(SKILL_SOURCE if mode == "skill" else PACKAGE_ROOT),
        "destination": str(destination),
        "destination_exists": destination.exists(),
    }


def _ignore(_directory: str, names: list[str]) -> set[str]:
    ignored = {"__pycache__", ".pytest_cache", ".pytest-tmp", "tests", ".git"}
    return {name for name in names if name in ignored or name.startswith("test-tmp-") or name.endswith(".pyc")}


def install(target: Path, mode: str = "plugin", replace: bool = False) -> dict:
    plan = plan_install(target, mode)
    source = Path(plan["source"])
    destination = Path(plan["destination"])
    if not source.is_dir():
        raise InstallError(f"source does not exist: {source}")
    if destination.exists() and not replace:
        raise InstallError(f"destination already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if destination.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        backup = destination.with_name(f"{destination.name}.backup-{stamp}")
        destination.replace(backup)
    staging = destination.with_name(f".{destination.name}-staging")
    if staging.exists():
        raise InstallError(f"staging collision: {staging}")
    try:
        shutil.copytree(source, staging, ignore=_ignore)
        staging.replace(destination)
    except Exception:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        if backup and backup.exists() and not destination.exists():
            backup.replace(destination)
        raise
    return {**plan, "installed": str(destination), "backup": str(backup) if backup else None}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="Codex or agent root to install under")
    parser.add_argument("--mode", choices=("skill", "plugin"), default="plugin")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    result = plan_install(args.target, args.mode) if args.dry_run else install(args.target, args.mode, args.replace)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
