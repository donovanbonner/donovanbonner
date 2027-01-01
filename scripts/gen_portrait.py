#!/usr/bin/env python3
"""Turn Donovan's profile photo into a readable ASCII portrait.

The source photo is never committed. Pass a local path, or let the script
download the public profile image into a temp file.

    python3 scripts/gen_portrait.py
    python3 scripts/gen_portrait.py /path/to/photo.jpg
"""
from __future__ import annotations

import os
import sys
import tempfile
import urllib.request

import cv2
import numpy as np
from PIL import Image

PHOTO_URL = (
    "https://pbs.twimg.com/profile_images/1896400524754227200/m88Dlce3_400x400.jpg"
)
COLS = 60
ROWS = 36
RAMP = " .:-=+*#%@"
# Tighter than a full head-and-shoulders crop so the face gets more of the grid.
HEAD_SHOULDERS = 0.50
# >1 keeps mid-tone skin lighter so eyes and mouth stay darker than the cheeks.
MAP_GAMMA = 1.25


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
    except ImportError as exc:
        raise SystemExit(
            "rembg is required to segment the portrait. "
            "pip install rembg onnxruntime"
        ) from exc
    return remove(im.convert("RGBA"))


def crop_head_shoulders(im: Image.Image) -> Image.Image:
    alpha = np.array(im.split()[-1])
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0:
        return im
    left, right = int(xs.min()), int(xs.max())
    top, bottom = int(ys.min()), int(ys.max())
    cut = top + int((bottom - top) * HEAD_SHOULDERS)
    pad = 4
    box = (
        max(0, left - pad),
        max(0, top - pad),
        min(im.width, right + pad),
        min(im.height, cut),
    )
    return im.crop(box)


def face_mask(height: int, width: int) -> np.ndarray:
    """Soft ellipse over the face, ear, and headphone edge."""
    yy, xx = np.mgrid[0:height, 0:width]
    cx, cy, rx, ry = width * 0.63, height * 0.40, width * 0.23, height * 0.32
    falloff = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    return np.clip(1.2 * (1.0 - falloff), 0, 1)


def prepare_gray(im: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """Segmented grayscale with face CLAHE, unsharp, and edge emphasis."""
    rgba = np.array(im.convert("RGBA"))
    rgb, alpha = rgba[:, :, :3], rgba[:, :, 3]
    subject = alpha > 24
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gray = np.where(subject, gray, 255).astype(np.uint8)

    gray = np.where(subject, cv2.createCLAHE(2.0, (8, 8)).apply(gray), 255).astype(np.uint8)
    mask = face_mask(*gray.shape)
    face_eq = cv2.createCLAHE(3.2, (4, 4)).apply(gray)
    blended = gray.astype(np.float32) * (1 - mask) + face_eq.astype(np.float32) * mask
    gray = np.where(subject, blended, 255).astype(np.uint8)

    lifted = np.clip((gray / 255.0) ** 0.82 * 255.0 + 10, 0, 255)
    gray = np.where(subject, lifted, 255).astype(np.uint8)

    blur = cv2.GaussianBlur(gray, (0, 0), 1.0)
    sharp = cv2.addWeighted(gray, 2.7, blur, -1.7, 0)
    sharpened = gray.astype(np.float32) * (1 - mask) + sharp.astype(np.float32) * mask
    gray = np.clip(np.where(subject, sharpened, 255), 0, 255).astype(np.uint8)

    edges = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 0.6), 18, 70)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)
    marked = gray.astype(np.float32)
    strength = 0.38 + 0.32 * mask
    marked = np.where(subject & (edges > 0), np.clip(marked * (1 - strength) - 8, 0, 255), marked)

    # Lighten face midtones so eyes, nose, lips, and jaw stay darker than skin.
    mid = np.clip((marked - 80) / 90, 0, 1)
    marked = marked * (1 - mask * mid * 0.85) + np.clip(marked + 26, 0, 255) * (mask * mid * 0.85)
    return np.where(subject, marked, 255).astype(np.uint8), alpha


def to_ascii(gray: np.ndarray, alpha: np.ndarray, cols: int = COLS, rows: int = ROWS) -> list[str]:
    small = cv2.resize(gray, (cols, rows), interpolation=cv2.INTER_AREA)
    small_a = cv2.resize(alpha, (cols, rows), interpolation=cv2.INTER_AREA)
    last = len(RAMP) - 1
    lines = []
    for y in range(rows):
        chars = []
        for x in range(cols):
            if small_a[y, x] < 30:
                chars.append(" ")
                continue
            value = ((255 - int(small[y, x])) / 255.0) ** MAP_GAMMA
            idx = int(round(value * last))
            chars.append(RAMP[max(0, min(last, idx))])
        lines.append("".join(chars))
    return _trim_blank_edges(lines)


def _trim_blank_edges(lines: list[str]) -> list[str]:
    if not lines:
        return lines
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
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
    gray, alpha = prepare_gray(cut)
    return to_ascii(gray, alpha)


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else None
    for line in portrait_lines(path):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
