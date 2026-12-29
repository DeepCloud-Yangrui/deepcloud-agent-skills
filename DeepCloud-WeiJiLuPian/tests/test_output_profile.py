from pathlib import Path
import shutil
import sys
import uuid

from PIL import Image
import pytest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "deepcloud-weijilupian" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from normalize_candidate import normalize_image  # noqa: E402
from output_profile import validate_dimensions  # noqa: E402


@pytest.fixture
def runtime_dir():
    path = Path(__file__).resolve().parent / "_runtime" / uuid.uuid4().hex
    path.mkdir(parents=True)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def test_vertical_dimensions_accept_exact_ratio_and_reject_landscape():
    assert validate_dimensions(1080, 1920) == []
    assert validate_dimensions(900, 1600) == []
    assert any("9:16" in error for error in validate_dimensions(1920, 1080))


def test_normalize_uses_deterministic_resize_for_exact_ratio(runtime_dir):
    source = runtime_dir / "vertical.png"
    first = runtime_dir / "first.png"
    second = runtime_dir / "second.png"
    Image.new("RGB", (900, 1600), (16, 64, 128)).save(source)

    normalize_image(source, first)
    normalize_image(source, second)

    with Image.open(first) as image:
        assert image.size == (1080, 1920)
        assert image.mode == "RGB"
    assert first.read_bytes() == second.read_bytes()
