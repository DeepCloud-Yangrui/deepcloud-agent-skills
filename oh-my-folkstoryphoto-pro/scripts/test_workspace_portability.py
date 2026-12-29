"""Workspace migration regressions for native and portable path representations."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().with_name("workspace_layout.py")
if not MODULE_PATH.is_file():
    MODULE_PATH = (
        Path(__file__).resolve().parents[1]
        / "skills"
        / "oh-my-folkstoryphoto"
        / "scripts"
        / "workspace_layout.py"
    )
SPEC = importlib.util.spec_from_file_location("workspace_layout_portability", MODULE_PATH)
workspace_layout = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = workspace_layout
SPEC.loader.exec_module(workspace_layout)


class WorkspacePortabilityTests(unittest.TestCase):
    def make_workspace(self) -> tuple[Path, Path, Path]:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        workspace = Path(temporary.name).resolve()
        project = workspace / "活动项目"
        state = project / "08-系统文件" / "review-state.json"
        state.parent.mkdir(parents=True)
        state.write_text(
            json.dumps(
                {
                    "project_dir": str(project),
                    "phase": "repairing",
                    "images": [],
                    "reference_jobs": [],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return workspace, project, state

    def test_nested_native_pointer_migrates_to_portable_path(self):
        workspace, project, state = self.make_workspace()
        pointer_path = workspace / workspace_layout.ACTIVE_POINTER
        pointer_path.write_text(
            json.dumps({"state_file": str(state.relative_to(workspace))}),
            encoding="utf-8",
        )

        result = workspace_layout.apply_plan(workspace_layout.build_plan(workspace))

        pointer = json.loads(pointer_path.read_text(encoding="utf-8"))
        expected = (
            f"{workspace_layout.ONGOING_DIR}/活动项目/08-系统文件/review-state.json"
        )
        self.assertEqual(pointer["state_file"], expected)
        self.assertTrue((workspace / pointer["state_file"]).is_file())
        self.assertEqual(Path(result["validation"]["pointer_target"]), workspace / expected)
        self.assertFalse(project.exists())

    def test_json_rewrites_native_and_posix_paths_in_the_same_document(self):
        workspace, project, _state = self.make_workspace()
        request_path = project / "request.json"
        request_path.write_text(
            json.dumps(
                {
                    "native_absolute": str(project / "生成请求" / "01.png"),
                    "posix_absolute": (project / "生成请求" / "02.png").as_posix(),
                    "native_relative": str(Path(project.name) / "生成请求" / "03.png"),
                    "posix_relative": f"{project.name}/生成请求/04.png",
                    "note": "保留原文，不改动与路径无关的内容。",
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        workspace_layout.apply_plan(workspace_layout.build_plan(workspace))

        destination = workspace / workspace_layout.ONGOING_DIR / project.name
        revised = json.loads((destination / request_path.name).read_text(encoding="utf-8"))
        self.assertEqual(revised["native_absolute"], str(destination / "生成请求" / "01.png"))
        self.assertEqual(
            revised["posix_absolute"], (destination / "生成请求" / "02.png").as_posix()
        )
        self.assertEqual(
            revised["native_relative"],
            str(destination.relative_to(workspace) / "生成请求" / "03.png"),
        )
        self.assertEqual(
            revised["posix_relative"],
            f"{workspace_layout.ONGOING_DIR}/{project.name}/生成请求/04.png",
        )
        self.assertEqual(revised["note"], "保留原文，不改动与路径无关的内容。")


if __name__ == "__main__":
    unittest.main()
