#!/usr/bin/env python3
"""Generate the profile README card (light + dark) for donovanbonner.

One SVG per theme: ASCII portrait on the left, neofetch-style spec sheet on
the right. Facts below are the only copy the card is allowed to show.
"""
from __future__ import annotations

import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_portrait import portrait_lines  # noqa: E402

ROOT = os.path.dirname(HERE)
LIGHT_PATH = os.path.join(ROOT, "assets", "profile.svg")
DARK_PATH = os.path.join(ROOT, "assets", "dark", "profile.svg")

WIDTH = 980
HEIGHT = 680
FONT = (
    "ui-monospace,'SF Mono','JetBrains Mono','Cascadia Code',"
    "'Fira Code',Menlo,Consolas,monospace"
)
HANDLE = "donovanbonner"
SPEC_COLS = 52

# Spec sheet — only facts already on the profile or supplied for this redesign.
ROWS = [
    ("Role", "full-stack software engineer"),
    ("Location", "Atlanta, GA"),
    ("Building", "Swift-native consumer apps"),
    ("Now", "something new in stealth"),
    ("Focus", "ML, clean systems, shipping"),
]
LANGUAGE_LINES = [
    "Swift, TypeScript, Python",
    "Java, C#, C++",
]
CONTACTS = [
    ("LinkedIn", "linkedin.com/in/donovanbonner1"),
    ("X", "x.com/donovanbonnerr"),
    ("Email", "donovanbonner11@gmail.com"),
]

THEMES = {
    "light": {
        "bg": "#ffffff",
        "panel": "#f6f8fa",
        "ink": "#0d1117",
        "muted": "#57606a",
        "line": "#d0d7de",
        "dot": "#8c959f",
    },
    "dark": {
        "bg": "#0d1117",
        "panel": "#161b22",
        "ink": "#f0f6fc",
        "muted": "#8b949e",
        "line": "#30363d",
        "dot": "#6e7681",
    },
}


def leaders(key: str, value: str, cols: int = SPEC_COLS) -> str:
    used = 2 + len(key) + 1 + len(value)  # ". " + key + " " + value
    return "·" * max(2, cols - used)


def rule(title: str, cols: int = SPEC_COLS) -> str:
    body = f"— {title} "
    return body + "—" * max(0, cols - len(body))


def spec_tspan(x: int, y: int, key: str, value: str, theme: dict[str, str]) -> str:
    dots = leaders(key, value)
    return (
        f'    <tspan x="{x}" y="{y}">'
        f'<tspan fill="{theme["dot"]}">. </tspan>'
        f'<tspan font-weight="700">{escape(key)}</tspan>'
        f'<tspan fill="{theme["dot"]}"> {dots} </tspan>'
        f"<tspan>{escape(value)}</tspan>"
        f"</tspan>"
    )


def build_svg(theme: dict[str, str], ascii_lines: list[str]) -> str:
    ink, muted, line = theme["ink"], theme["muted"], theme["line"]
    ascii_y, leading = 70, 16
    height = max(HEIGHT, int(ascii_y + len(ascii_lines) * leading + 58))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" font-family="{FONT}" fill="none">',
        f'  <rect width="{WIDTH}" height="{height}" rx="14" fill="{theme["bg"]}"/>',
        f'  <rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="13" '
        f'fill="{theme["panel"]}" stroke="{line}" stroke-width="1.5"/>',
        f'  <circle cx="28" cy="26" r="5" fill="none" stroke="{muted}" stroke-opacity="0.7"/>',
        f'  <circle cx="46" cy="26" r="5" fill="none" stroke="{muted}" stroke-opacity="0.7"/>',
        f'  <circle cx="64" cy="26" r="5" fill="none" stroke="{muted}" stroke-opacity="0.7"/>',
        f'  <text x="{WIDTH - 24}" y="30" text-anchor="end" font-size="12" fill="{muted}">'
        f"~/{HANDLE}</text>",
        f'  <line x1="18" y1="44" x2="{WIDTH - 18}" y2="44" stroke="{line}" stroke-width="1"/>',
    ]

    ascii_x = 20
    parts.append(
        f'  <text x="{ascii_x}" y="{ascii_y}" font-size="14.5" fill="{ink}" '
        f'xml:space="preserve" style="white-space:pre">'
    )
    for i, row in enumerate(ascii_lines):
        y = ascii_y + i * leading
        parts.append(f'    <tspan x="{ascii_x}" y="{y}">{escape(row)}</tspan>')
    parts.append("  </text>")

    spec_x, y, lead = 530, 82, 22
    parts.append(
        f'  <text x="{spec_x}" y="{y}" font-size="13" fill="{ink}" '
        f'xml:space="preserve" style="white-space:pre">'
    )
    parts.append(
        f'    <tspan x="{spec_x}" y="{y}" font-weight="700">{HANDLE}</tspan>'
    )
    y += lead
    parts.append(
        f'    <tspan x="{spec_x}" y="{y}" fill="{muted}">{"—" * SPEC_COLS}</tspan>'
    )
    y += lead + 4
    for key, value in ROWS:
        parts.append(spec_tspan(spec_x, y, key, value, theme))
        y += lead
        if key == "Building":
            pad = SPEC_COLS - len("on the side")
            parts.append(
                f'    <tspan x="{spec_x}" y="{y}">{" " * pad}on the side</tspan>'
            )
            y += lead
    y += 8
    parts.append(
        f'    <tspan x="{spec_x}" y="{y}" fill="{muted}">{escape(rule("stack"))}</tspan>'
    )
    y += lead
    parts.append(spec_tspan(spec_x, y, "Languages", LANGUAGE_LINES[0], theme))
    y += lead
    parts.append(
        f'    <tspan x="{spec_x}" y="{y}" fill="{muted}">'
        f'{" " * (SPEC_COLS - len(LANGUAGE_LINES[1]))}{escape(LANGUAGE_LINES[1])}</tspan>'
    )
    y += lead + 8
    parts.append(
        f'    <tspan x="{spec_x}" y="{y}" fill="{muted}">{escape(rule("contact"))}</tspan>'
    )
    y += lead
    for key, value in CONTACTS:
        parts.append(spec_tspan(spec_x, y, key, value, theme))
        y += lead
    parts.append("  </text>")

    footer_y = height - 26
    parts.append(
        f'  <line x1="18" y1="{height - 46}" x2="{WIDTH - 18}" y2="{height - 46}" '
        f'stroke="{line}" stroke-width="1"/>'
    )
    parts.append(
        f'  <text x="24" y="{footer_y}" font-size="13" fill="{muted}">'
        f'<tspan fill="{ink}" font-weight="700">$ </tspan>'
        f"building something new in stealth"
        f'<tspan fill="{ink}"> █'
        f'<animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;0.5;0.5;1" dur="1.05s" repeatCount="indefinite"/>'
        f"</tspan></text>"
    )
    parts.append("</svg>\n")
    return "\n".join(parts)


def main() -> int:
    photo = sys.argv[1] if len(sys.argv) > 1 else None
    ascii_art = portrait_lines(photo)
    os.makedirs(os.path.dirname(DARK_PATH), exist_ok=True)
    with open(LIGHT_PATH, "w") as f:
        f.write(build_svg(THEMES["light"], ascii_art))
    with open(DARK_PATH, "w") as f:
        f.write(build_svg(THEMES["dark"], ascii_art))
    print(f"wrote {LIGHT_PATH}")
    print(f"wrote {DARK_PATH}")
    print(f"portrait {len(ascii_art)}x{len(ascii_art[0])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
