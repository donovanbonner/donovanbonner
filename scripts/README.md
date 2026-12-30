# profile asset generators

The profile README opens with a one-line thesis, then a single system-map
card. Light and dark SVGs are generated — edit the script, not the SVGs.

## scripts

- **`gen_svgs.py`** — writes `assets/card.svg` and `assets/dark/card.svg`.
  One layout draws both themes. Pure/static; no network.

The thesis line lives in `README.md` so it can be edited without regenerating.

## regenerate locally

```bash
python3 scripts/gen_svgs.py
```
