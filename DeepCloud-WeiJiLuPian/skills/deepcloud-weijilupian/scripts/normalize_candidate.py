"""Normalize a candidate image to the canonical release canvas."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageOps

from output_profile import RELEASE_SIZE


def normalize_image(
    source: Path,
    target: Path,
    size: tuple[int, int] = RELEASE_SIZE,
    crop_box: list[int] | tuple[int, int, int, int] | None = None,
) -> Path:
    source = Path(source)
    target = Path(target)
    if not source.is_file():
        raise FileNotFoundError(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as opened:
        image = ImageOps.exif_transpose(opened).convert("RGB")
        if image.width * 16 != image.height * 9:
            if crop_box is None:
                raise ValueError("non-9:16 source requires an approved safe crop")
            if len(crop_box) != 4:
                raise ValueError("safe crop requires four coordinates")
            left, top, right, bottom = crop_box
            if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
                raise ValueError("safe crop lies outside the image")
            if (right - left) * 16 != (bottom - top) * 9:
                raise ValueError("safe crop must use 9:16 ratio")
            image = image.crop((left, top, right, bottom))
        normalized = image.resize(size, resample=Image.Resampling.LANCZOS)
        if target.suffix.lower() in {".jpg", ".jpeg"}:
            normalized.save(target, format="JPEG", quality=95, optimize=False, progressive=False)
        else:
            normalized.save(target, format="PNG", optimize=False, compress_level=9)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("target")
    args = parser.parse_args()
    print(normalize_image(Path(args.source), Path(args.target)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
