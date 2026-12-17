"""Generates the banner, buttons, project cards and stack. Run: python3 scripts/build_assets.py"""
import json
import pathlib

from theme import (COMPACT, GAMES, MUTED, SURFACE, SYSTEMS, TEXT, WEB, WIDE, box, svg, text, write_asset)

ICONS = json.loads(pathlib.Path(__file__).with_name("icons.json").read_text(encoding="utf-8"))

BANNER_STYLE = (
    ".l{stroke-dasharray:700;animation:draw 2.2s ease-out both}@keyframes draw{from{stroke-dashoffset:700}}"
    ".c{animation:pop .4s ease-out both}@keyframes pop{from{opacity:0}}"
    ".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".p{animation:run 4s linear infinite}@keyframes run{from{stroke-dashoffset:520}to{stroke-dashoffset:0}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}.p{display:none}}")

BUTTONS = {
    "portfolio": ("gabincapelle.fr", 101,
                  '<circle cx="8" cy="8" r="7"/><ellipse cx="8" cy="8" rx="3" ry="7"/><path d="M1 8H15"/>'),
    "linkedin": ("LinkedIn", 57,
                 '<rect x="1" y="1" width="14" height="14" rx="2.5"/>'
                 '<path d="M4.8 7V11.5M4.8 4.5v.1M8 11.5V7M8 9c0-2.6 3.4-2.6 3.4 0v2.5"/>'),
    "email": ("Email", 36, '<rect x="1" y="2.5" width="14" height="11" rx="2"/><path d="M1.5 4L8 9l6.5-5"/>'),
}

TYPESCRIPT, RUST = ("TypeScript", "#3178c6"), ("Rust", "#dea584")
PROJECTS = [
    ("pdf2markdown", "obsidian-pdf2markdown", TYPESCRIPT, WEB,
     ("Obsidian plugin that turns PDFs into", "Markdown using Mistral OCR.")),
    ("git-tutor", "Git-Tutor", TYPESCRIPT, WEB,
     ("Interactive CLI to learn Git with", "exercises in isolated Docker containers.")),
    ("ft_ls", "ft_ls", RUST, SYSTEMS, ("The Unix ls command,", "rebuilt from scratch.")),
    ("ft_ping", "ft_ping", RUST, SYSTEMS, ("The ping network tool,", "rebuilt from scratch.")),
]

STACK = [
    ("systems/", SYSTEMS, ["Rust", "C", "C++"]),
    ("games/", GAMES, ["Unreal Engine 5"]),
    ("web/", WEB, ["TypeScript", "JavaScript", "React", "Vue", "Angular", "PHP"]),
    ("also/", MUTED, ["Java", "Python", "MySQL", "PostgreSQL"]),
    ("tooling/", MUTED, ["Git", "Versity", "Docker"]),
    ("os/", MUTED, ["macOS", "Windows", "Debian"]),
]


def git_graph(left, right, top, lane_gap):
    """Three branches whose last commit touches the right edge."""
    end, middle = right - 6, top + lane_gap
    start = left + 6
    length = end - start
    at = lambda ratio: round(start + length * ratio)
    bend = min(40, lane_gap * .6)

    def branch(fork, y):
        return (f"M{fork} {middle} C{fork + bend} {middle} {fork + bend} {y} {fork + 2 * bend} {y} H{end}")

    lanes = [
        ("web", WEB, middle, f"M{start} {middle} H{end}", [0, .1, .27, .6, 1]),
        ("systems", SYSTEMS, top, branch(at(.1), top), [.45, .72, 1]),
        ("games", GAMES, top + 2 * lane_gap, branch(at(.27), top + 2 * lane_gap), [.6, .82, 1]),
    ]
    lines, dots = [], []
    for index, (label, color, y, path, commits) in enumerate(lanes):
        lines.append(f'<path class="l" d="{path}" fill="none" stroke="{color}" stroke-width="3" '
                     f'style="animation-delay:{index * .3:.1f}s"/>')
        lines.append(f'<path class="p" d="{path}" fill="none" stroke="{TEXT}" stroke-width="3" '
                     f'stroke-linecap="round" stroke-dasharray="2 518" style="animation-delay:{index * 1.3:.1f}s"/>')
        lines.append(text(right, y - 16, label, 14, color, anchor="end"))
        dots += [f'<circle class="c" cx="{at(ratio)}" cy="{y}" r="6" fill="{color}" '
                 f'style="animation-delay:{ratio * 1.7:.2f}s"/>' for ratio in commits]
    return "".join(lines + dots)


def banner_text(name_size):
    role = text(0, 110, "fullstack · systems · games", 18, WEB)
    role = role.replace("</text>", '<tspan class="cur"> _</tspan></text>')
    return (text(0, 14, "~/CapelleGab", 15, MUTED)
            + text(-1, 74, "Gabin Capelle", name_size, sans=True, weight=800) + role
            + text(0, 152, "Apprentice developer @Everbloo", 15, MUTED)
            + text(0, 176, "Engineering student @ETNA · Paris", 15, MUTED))


def build_banner():
    label = ("Gabin Capelle: fullstack, systems and games developer. "
             "Apprentice at Everbloo, student at ETNA, Paris")
    write_asset("banner",
                svg(WIDE, 184, label, banner_text(54) + git_graph(470, WIDE, 34, 68), BANNER_STYLE),
                svg(COMPACT, 340, label, banner_text(52) + git_graph(0, COMPACT, 230, 50), BANNER_STYLE))


def build_buttons():
    for name, (label, text_width, icon) in BUTTONS.items():
        width = 36 + text_width + 13
        body = (box(0, 0, width, 32, SURFACE)
                + f'<g transform="translate(12 8)" fill="none" stroke="{MUTED}" stroke-width="1.4" '
                  f'stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
                + text(36, 21, label, 14, sans=True, weight=600))
        write_asset(f"btn-{name}", svg(width + 4, 32, label, body))


def build_projects():
    for index, (file_name, title, (language, color), accent, lines) in enumerate(PROJECTS):
        gap = 0 if index == len(PROJECTS) - 1 else 12
        description = " ".join(lines)
        wide = (box(0, 0, WIDE, 76) + text(24, 33, title, 17, weight=700)
                + text(24, 57, description, 15, MUTED, sans=True)
                + f'<circle cx="730" cy="38" r="6" fill="{color}"/>' + text(744, 43, language, 14, MUTED)
                + text(876, 44, "→", 18, accent, anchor="end"))
        compact = (box(0, 0, COMPACT, 132) + text(20, 34, title, 18, weight=700)
                   + text(20, 61, lines[0], 16, MUTED, sans=True) + text(20, 82, lines[1], 16, MUTED, sans=True)
                   + f'<circle cx="26" cy="108" r="6" fill="{color}"/>' + text(40, 113, language, 15, MUTED)
                   + text(400, 114, "→", 20, accent, anchor="end"))
        label = f"{title}: {description}"
        write_asset(file_name, svg(WIDE, 76 + gap, label, wide), svg(COMPACT, 132 + gap, label, compact))


def icon(name, x, y):
    if name == "Versity":
        return (f'<g transform="translate({x} {y})" fill="none" stroke="{SYSTEMS}" stroke-width="2">'
                '<path d="M3 5V11M3 9H11V6"/><circle cx="3" cy="3" r="2"/><circle cx="3" cy="13" r="2"/>'
                '<circle cx="11" cy="4" r="2"/></g>')
    if name == "MySQL":
        return (f'<g transform="translate({x} {y})" fill="none" stroke="#6fa8c9" stroke-width="1.6">'
                '<ellipse cx="8" cy="3.5" rx="6" ry="2.5"/>'
                '<path d="M2 3.5V12.5C2 13.9 4.7 15 8 15S14 13.9 14 12.5V3.5M2 8C2 9.4 4.7 10.5 8 10.5S14 9.4 14 8"/></g>')
    if name == "Windows":
        return "".join(f'<rect x="{x + dx}" y="{y + dy}" width="7.4" height="7.4" fill="#3ea6ff"/>'
                       for dx in (0, 8.6) for dy in (0, 8.6))
    return (f'<path transform="translate({x} {y}) scale(.6667)" d="{ICONS[name]["path"]}" '
            f'fill="{ICONS[name]["color"]}"/>')


def chips(names, left, top, right):
    """Lays chips out from left to right, wrapping at the right edge. Returns the markup and the bottom."""
    parts, x, y = [], left, top
    for name in names:
        width = round(36 + len(name) * 8.43 + 12)
        if x + width > right:
            x, y = left, y + 42
        parts.append(box(x, y, width, 34) + icon(name, x + 12, y + 9) + text(x + 36, y + 22, name, 14))
        x += width + 8
    return "".join(parts), y + 34


def build_stack():
    label = "Tech stack: " + ", ".join(name for _, _, names in STACK for name in names)
    wide, compact, wide_y, compact_y = "", "", 0, 0
    for category, color, names in STACK:
        markup, bottom = chips(names, 104, wide_y, WIDE)
        wide += text(0, wide_y + 22, category, 15, color) + markup
        wide_y = bottom + 12
        markup, bottom = chips(names, 0, compact_y + 26, COMPACT)
        compact += text(0, compact_y + 14, category, 16, color) + markup
        compact_y = bottom + 20
    write_asset("stack", svg(WIDE, wide_y - 12, label, wide), svg(COMPACT, compact_y - 20, label, compact))


if __name__ == "__main__":
    build_banner()
    build_buttons()
    build_projects()
    build_stack()
