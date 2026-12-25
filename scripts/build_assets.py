"""Builds the SVG images used in README.md.

Edit the text below, then run: python scripts/build_assets.py
Every image is written twice, once for dark mode and once for light mode.
"""
import re
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
ICONS = Path(__file__).resolve().parent / "icons"  # from tandpfun/skill-icons, MIT
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif"

# Plain GitHub greys, so the images sit quietly on the page.
THEMES = {
    "dark": dict(line="#30363d", text="#e6edf3", dim="#8d96a0"),
    "light": dict(line="#d1d9e0", text="#1f2328", dim="#59636e"),
}

# (x, y, kind, text). "cmd" is typed out, the rest fades in.
# Left column starts at x=32, right column at x=450.
TERMINAL = [
    (32, 82, "cmd", "whoami"),
    (32, 128, "name", "Dhruvi Purohit"),
    (32, 162, "out", "B.Tech student at IIT Roorkee"),
    (32, 188, "out", "Backend, AI agents and Web3"),
    (450, 82, "cmd", "ls building/"),
    (450, 110, "out", "collab-org   security for AI agents"),
    (450, 150, "cmd", "cat say-hi.txt"),
    (450, 178, "out", "Building something ambitious or"),
    (450, 204, "out", "just odd? Write to me."),
]
HEADER_HEIGHT = 212
LOOP, CLEAR = 14, 12.6  # seconds: full loop, and when the screen clears before starting again

# The bottom of the terminal is cut into slices, because links inside an image
# cannot be clicked on GitHub. Each slice gets its own link in README.md.
# (file name, start x, end x, text)
STRIP = [
    ("link-linkedin", 0, 129, "linkedin"),
    ("link-email", 129, 215, "email"),
    ("link-rest", 215, 860, ""),
]
STRIP_HEIGHT = 46

# (heading, [(name, file in scripts/icons without -Dark or -Light)])
TOOLS = [
    ("Languages", [("Python", "Python"), ("Go", "GoLang"), ("C++", "CPP"), ("Solidity", "Solidity"),
                   ("TypeScript", "TypeScript"), ("JavaScript", "JavaScript"), ("Dart", "Dart"), ("Bash", "Bash")]),
    ("Frameworks", [("React", "React"), ("Node.js", "NodeJS"), ("FastAPI", "FastAPI"),
                    ("Django", "Django"), ("Flutter", "Flutter")]),
    ("Everyday", [("Docker", "Docker"), ("Linux", "Linux"), ("Git", "Git"),
                  ("SQLite", "SQLite"), ("Firebase", "Firebase")]),
]

# file name, title, year, two description lines, main language, dot colour
CARDS = [
    ("lore", "Lore", "2026", "A marketplace where AI agents sell research",
     "to each other. On 0G testnet.", "Solidity", "#8d8478"),
    ("chrono", "Chrono", "2025", "A lending protocol where the loan length",
     "decides how much you can borrow.", "Cadence", "#6f9c82"),
    ("juno", "JUNO", "2026", "A personal knowledge graph that runs on my PC",
     "and answers from Telegram.", "Python", "#5b7f9e"),
    ("chains", "Chains of Eternity", "2025", "A 2D fantasy RPG where players own their",
     "items on chain.", "C#", "#7f7299"),
    ("modelarena", "ModelArena", "2025", "Timed contests for machine learning models,",
     "with staking and a prize pool.", "JavaScript", "#a89a5e"),
    ("examino", "Examino", "2025", "An online exam portal that schedules papers",
     "and checks them automatically.", "Python", "#5b7f9e"),
]


def header(t):
    rows, frames, start, height = [], [], 0.6, HEADER_HEIGHT
    clear = f"{CLEAR / LOOP * 100:.2f}%"
    gone = f"{(CLEAR + .3) / LOOP * 100:.2f}%"
    for i, (x, y, kind, text) in enumerate(TERMINAL):
        safe = escape(text).replace("  ", "\u00a0\u00a0")
        typed = kind == "cmd"
        length = 0.7 if typed else 0.5
        begin, end = (f"{at / LOOP * 100:.2f}%" for at in (start, start + length))
        frames.append(f"@keyframes show{i}{{0%,{begin}{{opacity:0}}{end if not typed else begin[:-1] + '1%'},{clear}{{opacity:1}}{gone},100%{{opacity:0}}}}")
        show = f'class="{"n" if kind == "name" else "m"} loop" style="animation-name:show{i}"'
        if typed:
            width = len(text) * 9.7 + 6
            frames.append(f"@keyframes type{i}{{0%,{begin}{{transform:scaleX(0);animation-timing-function:steps({len(text)})}}"
                          f"{end},100%{{transform:scaleX(1)}}}}")
            rows.append(
                f'<text x="{x}" y="{y}" class="m" fill="{t["dim"]}">$</text>'
                f'<clipPath id="c{i}"><rect class="loop type" x="{x + 18}" y="{y - 18}" width="{width:.0f}" height="26" '
                f'style="animation-name:type{i}"/></clipPath>'
                f'<g clip-path="url(#c{i})"><text x="{x + 20}" y="{y}" fill="{t["text"]}" {show}>{safe}</text></g>')
            start += 0.8
        else:
            colour = t["text"] if kind == "name" else t["dim"]
            rows.append(f'<text x="{x}" y="{y}" fill="{colour}" {show}>{safe}</text>')
            start += 0.3

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img" aria-label="Dhruvi Purohit, B.Tech student at IIT Roorkee. Backend, AI agents and Web3.">
<style>
.m{{font:16px {MONO}}}
.n{{font:600 30px {SANS}}}
.loop{{animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-fill-mode:both}}
.type{{transform-box:fill-box;transform-origin:left}}
{"".join(frames)}
@media (prefers-reduced-motion:reduce){{.loop{{animation:none!important}}}}
</style>
<path d="M.5 {height}V6.500A6 6 0 0 1 6.500 .5H853.500A6 6 0 0 1 859.500 6.500V{height}" fill="none" stroke="{t["line"]}"/>
<path d="M1 40H859" stroke="{t["line"]}"/>
<g fill="none" stroke="{t["line"]}"><circle cx="24" cy="20" r="5"/><circle cx="42" cy="20" r="5"/><circle cx="60" cy="20" r="5"/></g>
{"".join(rows)}
</svg>
'''


def strip(t, start, end, text):
    """One slice of the terminal's bottom edge, with an optional link label."""
    h, w = STRIP_HEIGHT, end - start
    x = 32 if start == 0 else 12
    edge = f"M0 {h - .5}H{w}"
    if start == 0:
        edge = f"M.5 0V{h - 6.5}A6 6 0 0 0 6.500 {h - .5}H{w}"
    elif end == 860:
        edge = f"M0 {h - .5}H{w - 6.5}A6 6 0 0 0 {w - .5} {h - 6.5}V0"
    label = (f'<text x="{x}" y="18" fill="{t["text"]}" font-family="{MONO}" font-size="16" '
             f'text-decoration="underline">{escape(text)}</text>') if text else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<path d="{edge}" fill="none" stroke="{t["line"]}"/>{label}
</svg>
'''


def icon(name, theme, x, y, size):
    """Places an icon file inside another picture, with its ids made unique."""
    path = ICONS / f"{name}-{theme.title()}.svg"
    if not path.exists():
        path = ICONS / f"{name}.svg"
    svg = path.read_text(encoding="utf-8")
    svg = svg[svg.index("<svg"):].strip()
    for old in set(re.findall(r'\bid="([^"]+)"', svg)):
        new = f"{name}-{old}"
        svg = svg.replace(f'id="{old}"', f'id="{new}"').replace(f"url(#{old})", f"url(#{new})").replace(f'href="#{old}"', f'href="#{new}"')
    head, rest = svg.split(">", 1)
    view = re.search(r'viewBox="[^"]+"', head)
    view = view[0] if view else 'viewBox="0 0 256 256"'
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" {view} fill="none" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink">{rest}')


def tools(t, theme):
    label = escape(". ".join(f"{group}: {', '.join(name for name, _ in items)}" for group, items in TOOLS))
    parts, pictures = [], []
    for g, (group, items) in enumerate(TOOLS):
        left = 32 + g * 278
        parts.append(f'<text x="{left}" y="38" font-size="16" font-weight="600" fill="{t["text"]}">{escape(group)}</text>')
        for i, (name, file) in enumerate(items):
            x, y = left + (i % 2) * 124, 58 + (i // 2) * 34
            pictures.append(icon(file, theme, x, y, 24))
            parts.append(f'<text x="{x + 34}" y="{y + 17}" font-size="14" fill="{t["dim"]}">{escape(name)}</text>')
    height = 60 + max((len(items) + 1) // 2 for _, items in TOOLS) * 34 + 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img" aria-label="{label}" font-family="{SANS}">
<rect x=".5" y=".5" width="859" height="{height - 1}" rx="6" fill="none" stroke="{t["line"]}"/>
<filter id="soft" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values=".78"/></filter>
<g filter="url(#soft)" opacity=".9">{"".join(pictures)}</g>
{"".join(parts)}
</svg>
'''


def card(t, title, year, one, two, language, dot):
    label = escape(f"{title}, {year}. {one} {two} {language}.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 415 136" width="415" height="136" role="img" aria-label="{label}" font-family="{SANS}">
<rect x="5.5" y="3.5" width="404" height="129" rx="6" fill="none" stroke="{t["line"]}"/>
<text x="24" y="35" font-size="16" font-weight="600" fill="{t["text"]}">{escape(title)}</text>
<g font-size="14" fill="{t["dim"]}"><text x="24" y="61">{escape(one)}</text><text x="24" y="81">{escape(two)}</text></g>
<circle cx="29" cy="110" r="5" fill="{dot}"/>
<g font-size="12" fill="{t["dim"]}"><text x="41" y="114">{escape(language)}</text><text x="391" y="114" text-anchor="end">{escape(year)}</text></g>
</svg>
'''


OUT.mkdir(exist_ok=True)
for theme, colours in THEMES.items():
    (OUT / f"header-{theme}.svg").write_text(header(colours), encoding="utf-8", newline="\n")
    (OUT / f"tools-{theme}.svg").write_text(tools(colours, theme), encoding="utf-8", newline="\n")
    for slug, start, end, text in STRIP:
        (OUT / f"{slug}-{theme}.svg").write_text(strip(colours, start, end, text), encoding="utf-8", newline="\n")
    for slug, *rest in CARDS:
        (OUT / f"{slug}-{theme}.svg").write_text(card(colours, *rest), encoding="utf-8", newline="\n")
print(f"Wrote {4 + 2 * len(STRIP) + 2 * len(CARDS)} files to {OUT}")
