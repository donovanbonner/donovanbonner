# profile asset generators

The profile README is a single neofetch-style SVG card: an ASCII portrait on
the left and a spec sheet on the right. Light and dark variants swap through
`prefers-color-scheme`. Everything under `assets/` is generated — edit these
scripts, not the SVGs.

## scripts

- **`gen_portrait.py`** — downloads or opens a photo, crops to head and
  shoulders, and prints the ASCII portrait. The source photo is not committed.
  The person is segmented with `rembg` and cropped tightly to the face.
  Face-region CLAHE, unsharp, and edge emphasis keep the eyes and mouth
  readable.
- **`gen_profile.py`** — writes `assets/profile.svg` and
  `assets/dark/profile.svg` from that portrait plus the facts already on the
  profile.

## regenerate locally

```bash
pip install pillow numpy opencv-python-headless rembg onnxruntime
python3 scripts/gen_profile.py
# or pass a local photo:
python3 scripts/gen_profile.py /path/to/photo.jpg
```
