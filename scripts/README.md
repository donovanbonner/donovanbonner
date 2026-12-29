# profile asset generators

Hand-authored SVG banners for the profile README (monochrome terminal
aesthetic, dark/light via `prefers-color-scheme`). Everything under `assets/`
is generated — edit these scripts, not the SVGs.

## scripts

- **`gen_svgs.py`** — header, section labels, whoami, work (NeuroScan AI),
  the "building in stealth" teaser, and footer. Pure/static; no network.

Light variants are authored with dark ink; dark variants are derived by a
color swap, so the two never drift.

## regenerate locally

```bash
python3 scripts/gen_svgs.py
```
