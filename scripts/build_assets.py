"""Builds the SVG images used in README.md.

Edit the text below, then run: python scripts/build_assets.py
Every image is written twice, once for dark mode and once for light mode.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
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
    (450, 110, "out", "collab-org"),
    (450, 162, "out", "Accountability and security for"),
    (450, 188, "out", "AI agents in open source"),
]
HEADER_HEIGHT = 216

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
    rows, delay, height = [], 0.3, HEADER_HEIGHT
    for i, (x, y, kind, text) in enumerate(TERMINAL):
        safe = escape(text).replace("  ", "\u00a0\u00a0")
        if kind == "cmd":
            width = len(text) * 9.7 + 6
            rows.append(
                f'<text x="{x}" y="{y}" class="m" fill="{t["dim"]}">$</text>'
                f'<clipPath id="c{i}"><rect class="type" x="{x + 18}" y="{y - 18}" width="{width:.0f}" height="26" '
                f'style="animation-delay:{delay:.1f}s"/></clipPath>'
                f'<text x="{x + 20}" y="{y}" class="m" fill="{t["text"]}" clip-path="url(#c{i})">{safe}</text>')
            delay += 0.8
        else:
            colour = t["text"] if kind == "name" else t["dim"]
            size = "n" if kind == "name" else "m"
            rows.append(f'<text x="{x}" y="{y}" class="{size} fade" fill="{colour}" '
                        f'style="animation-delay:{delay:.1f}s">{safe}</text>')
            delay += 0.3

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img" aria-label="Dhruvi Purohit, B.Tech student at IIT Roorkee. Backend, AI agents and Web3.">
<style>
.m{{font:16px {MONO}}}
.n{{font:600 30px {SANS}}}
.type{{transform-box:fill-box;transform-origin:left;animation:type .7s steps(12) both}}
.fade{{animation:fade .5s ease-out both}}
@keyframes type{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.type,.fade{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="859" height="{height - 1}" rx="6" fill="none" stroke="{t["line"]}"/>
<path d="M1 40H859" stroke="{t["line"]}"/>
<g fill="none" stroke="{t["line"]}"><circle cx="24" cy="20" r="5"/><circle cx="42" cy="20" r="5"/><circle cx="60" cy="20" r="5"/></g>
{"".join(rows)}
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
    for slug, *rest in CARDS:
        (OUT / f"{slug}-{theme}.svg").write_text(card(colours, *rest), encoding="utf-8", newline="\n")
print(f"Wrote {2 + 2 * len(CARDS)} files to {OUT}")
