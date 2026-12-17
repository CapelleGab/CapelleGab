"""Shared palette, SVG helpers and variant writer for the README assets.

Every asset uses the full README width: nothing is inset, so left and right edges line up with the text.
- <name>.svg / <name>-light.svg: wide layout, one file per GitHub theme.
- <name>-compact.svg: narrow layout. It switches theme by itself, because GitHub's theme script enables any
  <source> mentioning prefers-color-scheme regardless of the width condition next to it.
"""
import pathlib
import re
from html import escape

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
WIDE, COMPACT = 900, 420

TEXT, MUTED, BORDER, SURFACE = "#e6edf3", "#8b949e", "#30363d", "#21262d"
WEB, SYSTEMS, GAMES = "#ff7a45", "#3ddbd9", "#a78bfa"
LIGHT = {TEXT: "#1f2328", MUTED: "#59636e", BORDER: "#d1d9e0", SURFACE: "#eff2f5",
         WEB: "#bc4c00", SYSTEMS: "#0f766e", GAMES: "#6e40c9", "#f7df1e": "#8a7500", "#a8b9cc": "#57606a"}

BASE_STYLE = ("text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}"
              ".s{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}")


def text(x, y, content, size=15, fill=TEXT, sans=False, weight=None, anchor=None):
    attributes = f'x="{x}" y="{y}" font-size="{size}" fill="{fill}"'
    attributes += ' class="s"' if sans else ""
    attributes += f' font-weight="{weight}"' if weight else ""
    attributes += f' text-anchor="{anchor}"' if anchor else ""
    return f"<text {attributes}>{escape(content)}</text>"


def box(x, y, width, height, fill="none"):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{width - 1}" height="{height - 1}" rx="6" '
            f'fill="{fill}" stroke="{BORDER}"/>')


def svg(width, height, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f"<style>{BASE_STYLE}{style}</style>{body}</svg>\n")


def to_light(content):
    pattern = "|".join(map(re.escape, LIGHT))
    return re.sub(pattern, lambda match: LIGHT[match.group(0)], content)


def to_adaptive(content):
    rules = "".join(f'[fill="{dark}"]{{fill:{light}}}[stroke="{dark}"]{{stroke:{light}}}'
                    for dark, light in LIGHT.items() if dark in content)
    return content.replace("</style>", f"@media (prefers-color-scheme:light){{{rules}}}</style>", 1)


def write_asset(name, wide, compact=None):
    (ASSETS / f"{name}.svg").write_text(wide, encoding="utf-8")
    (ASSETS / f"{name}-light.svg").write_text(to_light(wide), encoding="utf-8")
    if compact:
        (ASSETS / f"{name}-compact.svg").write_text(to_adaptive(compact), encoding="utf-8")
