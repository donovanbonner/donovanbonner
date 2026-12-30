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
# Keep the beanie, headphones, face, and the top of the jacket.
HEAD_SHOULDERS = 0.56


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


def prepare_gray(im: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """Segmented grayscale with CLAHE, gamma, and edge emphasis."""
    rgba = np.array(im.convert("RGBA"))
    rgb, alpha = rgba[:, :, :3], rgba[:, :, 3]
    subject = alpha > 24
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gray = np.where(subject, gray, 255).astype(np.uint8)

    clahe = cv2.createCLAHE(clipLimit=2.6, tileGridSize=(6, 6))
    gray = np.where(subject, clahe.apply(gray), 255).astype(np.uint8)

    # Lift midtones so skin stays lighter than the beanie and jacket.
    lifted = np.clip((gray / 255.0) ** 0.70 * 255.0 + 8, 0, 255)
    gray = np.where(subject, lifted, 255).astype(np.uint8)
    gray = np.where(subject, cv2.bilateralFilter(gray, 5, 40, 40), 255).astype(np.uint8)

    blur = cv2.GaussianBlur(gray, (0, 0), 0.8)
    edges = cv2.Canny(blur, 28, 90)
    edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)
    marked = gray.astype(np.float32)
    marked = np.where(subject & (edges > 0), np.clip(marked * 0.52 - 4, 0, 255), marked)
    marked = _lighten_face(marked, subject)
    return np.where(subject, marked, 255).astype(np.uint8), alpha


def _lighten_face(gray: np.ndarray, subject: np.ndarray) -> np.ndarray:
    """Keep the face mid-tone so eyes, nose, and mouth stay visible."""
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy, rx, ry = w * 0.62, h * 0.38, w * 0.22, h * 0.28
    falloff = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    mask = np.clip(1.2 * (1.0 - falloff), 0, 1)
    lifted = np.clip(gray + 28, 0, 255)
    # Dark feature pixels stay dark; mid-tone skin opens up.
    keep = np.clip((gray - 70) / 80, 0, 1)
    mixed = gray * (1 - mask * keep) + lifted * (mask * keep)
    return np.where(subject, mixed, gray)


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
            idx = int(round((255 - int(small[y, x])) / 255 * last))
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
