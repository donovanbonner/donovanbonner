#!/usr/bin/env python3
"""Turn Donovan's profile photo into a head-and-shoulders ASCII portrait.

The source photo is never committed. Pass a local path, or let the script
download the public profile image into a temp file. Background removal uses
rembg when it is installed; otherwise the crop still runs, with a busier
backdrop.

    python3 scripts/gen_portrait.py
    python3 scripts/gen_portrait.py /path/to/photo.jpg
"""
from __future__ import annotations

import os
import sys
import tempfile
import urllib.request

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

PHOTO_URL = (
    "https://pbs.twimg.com/profile_images/1896400524754227200/m88Dlce3_400x400.jpg"
)
COLS = 56
RAMP = " .:-=+*#%@"
# JetBrains Mono is ~0.56em wide; 15px leading keeps the face from squashing.
CHAR_ASPECT = 8.4 / 15.0
HEAD_SHOULDERS = 0.70  # fraction of the subject height to keep


def download_photo(dest: str) -> str:
    req = urllib.request.Request(PHOTO_URL, headers={"User-Agent": "donovanbonner-profile"})
    with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as out:
        out.write(resp.read())
    return dest


def load_photo(path: str | None) -> Image.Image:
    if path:
        return Image.open(path).convert("RGBA")
    tmp = os.path.join(tempfile.gettempdir(), "donovan-profile-photo.jpg")
    download_photo(tmp)
    return Image.open(tmp).convert("RGBA")


def cut_background(im: Image.Image) -> Image.Image:
    try:
        from rembg import remove
    except ImportError:
        print(
            "rembg is not installed; keeping the original background. "
            "pip install rembg onnxruntime",
            file=sys.stderr,
        )
        return im.convert("RGBA")
    return remove(im.convert("RGBA"))


def crop_head_shoulders(im: Image.Image) -> Image.Image:
    alpha = im.split()[-1]
    bbox = alpha.point(lambda p: 255 if p > 20 else 0).getbbox()
    if not bbox:
        return im
    left, top, right, bottom = bbox
    height = bottom - top
    cut = top + int(height * HEAD_SHOULDERS)
    pad = 6
    box = (
        max(0, left - pad),
        max(0, top - pad),
        min(im.width, right + pad),
        min(im.height, cut),
    )
    return im.crop(box)


def to_gray(im: Image.Image) -> Image.Image:
    """Composite onto white, lift shadows, and open up the face."""
    rgba = im.convert("RGBA")
    white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    gray = Image.alpha_composite(white, rgba).convert("L")

    lut = [int(((i / 255.0) ** 0.80) * 255) for i in range(256)]
    gray = gray.point(lut)
    gray = _boost_face(gray)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.42)
    return gray.filter(ImageFilter.UnsharpMask(radius=1.0, percent=190, threshold=1))


def _boost_face(gray: Image.Image) -> Image.Image:
    """Local contrast on the face so eyes and mouth survive the ASCII ramp."""
    w, h = gray.size
    px = gray.load()
    # Face sits upper-right in this three-quarter crop.
    cx, cy = w * 0.62, h * 0.34
    rx, ry = w * 0.24, h * 0.26
    samples = []
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 0.45:
                samples.append(px[x, y])
    if not samples:
        return gray
    face_mean = sum(samples) / len(samples)
    out = gray.copy()
    dest = out.load()
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            falloff = nx * nx + ny * ny
            if falloff >= 1.0:
                continue
            mask = min(1.0, 1.15 * (1.0 - falloff))
            boosted = (px[x, y] - face_mean) * 1.65 + face_mean
            dest[x, y] = int(max(0, min(255, px[x, y] * (1 - mask) + boosted * mask)))
    return out


def to_ascii(gray: Image.Image, cols: int = COLS) -> list[str]:
    rows = max(8, round(cols * (gray.height / gray.width) * CHAR_ASPECT))
    small = gray.resize((cols, rows), Image.Resampling.LANCZOS)
    px = small.load()
    last = len(RAMP) - 1
    lines = []
    for y in range(rows):
        chars = []
        for x in range(cols):
            # Dark pixels become dense glyphs so the portrait reads on white.
            idx = round((255 - px[x, y]) / 255 * last)
            chars.append(RAMP[idx])
        lines.append("".join(chars))
    return _trim_blank_columns(lines)


def _trim_blank_columns(lines: list[str]) -> list[str]:
    if not lines:
        return lines
    width = len(lines[0])
    left = 0
    while left < width and all(row[left] == " " for row in lines):
        left += 1
    right = width
    while right > left and all(row[right - 1] == " " for row in lines):
        right -= 1
    return [row[left:right] for row in lines]


def portrait_lines(path: str | None = None) -> list[str]:
    photo = load_photo(path)
    cut = crop_head_shoulders(cut_background(photo))
    return to_ascii(to_gray(cut))


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else None
    for line in portrait_lines(path):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
