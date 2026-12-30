#!/usr/bin/env python3
"""Generate the profile README system-map card (light + dark).

One layout function draws both themes, so light and dark never drift.
The thesis line lives in README.md so it can be edited without regenerating.
"""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
DARK_DIR = os.path.join(ASSETS, "dark")

SANS = (
    "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
)
MONO = (
    "ui-monospace,'SF Mono','JetBrains Mono','Cascadia Code',"
    "'Fira Code',Menlo,Consolas,monospace"
)

# Cool graphite plate. Accent is a deep ink-teal, used on the stack rail
# and the stealth mark so the card stays quiet.
THEMES = {
    "light": {
        "page": "#ffffff",
        "card": "#f4f6f8",
        "stroke": "#d0d7de",
        "ink": "#1f2328",
        "muted": "#59636e",
        "rail": "#0f5c6b",
        "layer": "#ffffff",
        "layer_stroke": "#d8dee4",
        "split": "#d0d7de",
    },
    "dark": {
        "page": "#0d1117",
        "card": "#161b22",
        "stroke": "#30363d",
        "ink": "#e6edf3",
        "muted": "#9198a1",
        "rail": "#3d9aaa",
        "layer": "#0d1117",
        "layer_stroke": "#30363d",
        "split": "#30363d",
    },
}

W, H = 880, 512

LAYERS = (
    ("SwiftUI", "app layer"),
    ("Pure Swift core", "domain rules · Foundation only"),
    ("Data layer", "behind protocols"),
    ("Supabase / Postgres", "row-level security · SQL tests"),
)

LANGUAGES = ("Swift", "TypeScript", "Python", "Java", "C#", "C++")


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def card(theme_name: str) -> str:
    t = THEMES[theme_name]
    parts: list[str] = []

    def add(fragment: str) -> None:
        parts.append(fragment)

    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">'
    )
    add('<title id="title">Donovan Bonner — system map</title>')
    add(
        "<desc id=\"desc\">Full-stack software engineer in Atlanta, GA. "
        "Building something new in stealth, and Swift-native consumer apps "
        "on the side. The stealth iOS app is a SwiftUI app layer over a "
        "pure-Swift core with Foundation-only domain rules, a data layer "
        "behind protocols, and Supabase/Postgres with row-level security "
        "and SQL tests, covered by about 540 unit tests. Languages: Swift, "
        "TypeScript, Python, Java, C#, C++. Into ML, clean systems, and "
        "shipping.</desc>"
    )
    add(f'<rect width="{W}" height="{H}" rx="18" fill="{t["page"]}"/>')
    add(
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" '
        f'fill="{t["card"]}" stroke="{t["stroke"]}" stroke-width="2"/>'
    )

    # Left column: identity
    lx = 40
    add(
        f'<text x="{lx}" y="58" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="26" font-weight="700" letter-spacing="-0.4">'
        f"Donovan Bonner</text>"
    )
    add(
        f'<text x="{lx}" y="86" fill="{t["muted"]}" font-family="{SANS}" '
        f'font-size="14">Full-stack software engineer</text>'
    )
    add(
        f'<text x="{lx}" y="108" fill="{t["muted"]}" font-family="{MONO}" '
        f'font-size="13">Atlanta, GA</text>'
    )

    add(
        f'<circle cx="{lx + 5}" cy="148" r="4.5" fill="{t["rail"]}"/>'
    )
    add(
        f'<text x="{lx + 18}" y="153" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="13.5" font-weight="650">Building something new in stealth</text>'
    )
    add(
        f'<text x="{lx}" y="184" fill="{t["muted"]}" font-family="{SANS}" '
        f'font-size="13">Swift-native consumer apps,</text>'
    )
    add(
        f'<text x="{lx}" y="202" fill="{t["muted"]}" font-family="{SANS}" '
        f'font-size="13">on the side.</text>'
    )

    add(
        f'<text x="{lx}" y="268" fill="{t["rail"]}" font-family="{MONO}" '
        f'font-size="11" font-weight="650" letter-spacing="1.5">FOCUS</text>'
    )
    add(
        f'<text x="{lx}" y="292" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="14">ML</text>'
    )
    add(
        f'<text x="{lx}" y="314" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="14">Clean systems</text>'
    )
    add(
        f'<text x="{lx}" y="336" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="14">Shipping</text>'
    )

    add(
        f'<text x="{lx}" y="380" fill="{t["rail"]}" font-family="{MONO}" '
        f'font-size="11" font-weight="650" letter-spacing="1.5">'
        f"LANGUAGES</text>"
    )
    lang_y = 404
    for i, lang in enumerate(LANGUAGES):
        col = i % 2
        row = i // 2
        add(
            f'<text x="{lx + col * 118}" y="{lang_y + row * 24}" '
            f'fill="{t["ink"]}" font-family="{SANS}" font-size="14">'
            f"{esc(lang)}</text>"
        )

    # Split
    add(
        f'<line x1="300" y1="36" x2="300" y2="{H - 36}" '
        f'stroke="{t["split"]}" stroke-width="1"/>'
    )

    # Right column: architecture stack
    rx = 332
    add(
        f'<text x="{rx}" y="52" fill="{t["rail"]}" font-family="{MONO}" '
        f'font-size="12" font-weight="650" letter-spacing="1.6">'
        f"HOW THE APP IS BUILT</text>"
    )
    add(
        f'<text x="{W - 40}" y="52" fill="{t["muted"]}" font-family="{MONO}" '
        f'font-size="12" text-anchor="end">stealth iOS</text>'
    )

    layer_x = rx
    layer_w = W - 40 - rx
    layer_h = 72
    gap = 14
    first_y = 76
    rail_x = rx + 22

    rail_top = first_y + 16
    rail_bot = first_y + 3 * (layer_h + gap) + layer_h - 16
    add(
        f'<line x1="{rail_x}" y1="{rail_top}" x2="{rail_x}" y2="{rail_bot}" '
        f'stroke="{t["rail"]}" stroke-opacity="0.4" stroke-width="2"/>'
    )

    for i, (name, detail) in enumerate(LAYERS):
        y = first_y + i * (layer_h + gap)
        add(
            f'<rect x="{layer_x}" y="{y}" width="{layer_w}" height="{layer_h}" '
            f'rx="10" fill="{t["layer"]}" stroke="{t["layer_stroke"]}" '
            f'stroke-width="1"/>'
        )
        cy = y + layer_h / 2
        add(
            f'<circle cx="{rail_x}" cy="{cy}" r="5.5" fill="{t["layer"]}" '
            f'stroke="{t["rail"]}" stroke-width="2"/>'
        )
        add(
            f'<text x="{rx + 44}" y="{cy + 5}" fill="{t["ink"]}" '
            f'font-family="{SANS}" font-size="16" font-weight="650">'
            f"{esc(name)}</text>"
        )
        add(
            f'<text x="{W - 56}" y="{cy + 5}" fill="{t["muted"]}" '
            f'font-family="{MONO}" font-size="12.5" text-anchor="end">'
            f"{esc(detail)}</text>"
        )

    tests_y = first_y + 4 * (layer_h + gap) + 6
    add(
        f'<text x="{rx}" y="{tests_y}" fill="{t["ink"]}" font-family="{SANS}" '
        f'font-size="14" font-weight="600">About 540 unit tests</text>'
    )

    add("</svg>\n")
    return "\n".join(parts)


def write_assets() -> None:
    os.makedirs(DARK_DIR, exist_ok=True)
    light_path = os.path.join(ASSETS, "card.svg")
    dark_path = os.path.join(DARK_DIR, "card.svg")
    with open(light_path, "w", encoding="utf-8") as f:
        f.write(card("light"))
    with open(dark_path, "w", encoding="utf-8") as f:
        f.write(card("dark"))
    print("wrote", light_path)
    print("wrote", dark_path)


if __name__ == "__main__":
    write_assets()
