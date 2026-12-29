from pathlib import Path
import shutil
import sys
import uuid

import pytest


PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "scripts"))

from install_local import InstallError, install, plan_install  # noqa: E402


@pytest.fixture
def runtime_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def test_dry_run_plans_plugin_without_writing(runtime_dir):
    value = plan_install(runtime_dir, mode="plugin")
    assert value["skill_id"] == "deepcloud-weijilupian"
    assert value["display_name"] == "DeepCloud-WeiJiLuPian"
    assert value["destination"].endswith("plugins\\deepcloud-weijilupian") or value["destination"].endswith("plugins/deepcloud-weijilupian")
    assert not (runtime_dir / "plugins").exists()


def test_plugin_install_keeps_original_skill_and_pointer_untouched(runtime_dir):
    original = runtime_dir / "plugins" / "oh-my-folkstoryphoto" / "sentinel.txt"
    original.parent.mkdir(parents=True)
    original.write_text("keep", encoding="utf-8")
    pointer = runtime_dir / ".oh-my-folkstoryphoto-review.json"
    pointer.write_text("keep", encoding="utf-8")

    result = install(runtime_dir, mode="plugin")
    destination = Path(result["installed"])
    assert (destination / "hooks" / "hooks.json").is_file()
    assert (destination / "skills" / "deepcloud-weijilupian" / "SKILL.md").is_file()
    assert original.read_text(encoding="utf-8") == "keep"
    assert pointer.read_text(encoding="utf-8") == "keep"


def test_install_refuses_collision_without_replace(runtime_dir):
    install(runtime_dir, mode="skill")
    with pytest.raises(InstallError, match="already exists"):
        install(runtime_dir, mode="skill")
