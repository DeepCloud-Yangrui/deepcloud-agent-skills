"""Canonical vertical output profile."""

from __future__ import annotations


ASPECT_RATIO = "9:16"
RELEASE_SIZE = (1080, 1920)


def validate_dimensions(width: int, height: int) -> list[str]:
    errors: list[str] = []
    if width <= 0 or height <= 0:
        return ["image dimensions must be positive"]
    if width * 16 != height * 9:
        errors.append(f"image must use 9:16 portrait ratio, got {width}x{height}")
    return errors


def profile() -> dict:
    return {"aspect_ratio": ASPECT_RATIO, "width": RELEASE_SIZE[0], "height": RELEASE_SIZE[1]}
