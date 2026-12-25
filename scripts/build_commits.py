"""Builds the commits picture: my commit boxes leave the calendar and spell words.

Usage: python scripts/build_commits.py OUTPUT_FOLDER
Needs GITHUB_TOKEN, which the workflow provides.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

USER = "Anna-Hax"
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLOURS = {
    "dark": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    "light": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
}
STEP, SIZE, LEFT, TOP, WIDTH, HEIGHT = 15.6, 12, 11, 12, 846, 134
LOOP = 16  # seconds
WORDS = ["BUILD", "SHIP", "REPEAT"]
WORD_STEP, WORD_SCALE = 23, 1.65  # boxes grow a little when they form letters
# Percent of the loop where each word is held, then the calendar until the end.
HOLDS = [(22, 38), (45, 59), (66, 82)]
BACK = 90
FONT = {  # 3 by 5 letters
    "A": "010101111101101", "B": "110101110101110", "D": "110101101101110",
    "E": "111100110100111", "H": "101101111101101", "I": "111010010010111",
    "L": "100100100100111", "P": "110101110100100", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111",
}


def fetch_days():
    """Returns [week, weekday, level] for every day of the last year."""
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub returned an error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[w, day["weekday"], LEVELS.index(day["contributionLevel"])]
            for w, week in enumerate(weeks) for day in week["contributionDays"]]


def spell(word):
    """Returns the centre of every box needed to write the word, left to right."""
    columns = len(word) * 4 - 1
    left = (WIDTH - (columns - 1) * WORD_STEP) / 2
    top = (HEIGHT - 4 * WORD_STEP) / 2
    return sorted((left + (n * 4 + i % 3) * WORD_STEP, top + i // 3 * WORD_STEP)
                  for n, letter in enumerate(word) for i, on in enumerate(FONT[letter]) if on == "1")


def picture(days, colours):
    empty, boxes = [], []
    for week, weekday, level in days:
        x, y = LEFT + week * STEP, TOP + weekday * STEP
        empty.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{SIZE}" height="{SIZE}" rx="2"/>')
        if level:
            boxes.append((x, y, level))
    words = [spell(word) for word in WORDS]

    # If a word needs more boxes than there are commit days, some boxes split in
    # two. If it needs fewer, some boxes share a place.
    count = max([len(boxes)] + [len(word) for word in words]) if boxes else 0
    moving = []
    for i in range(count):
        x, y, level = boxes[i * len(boxes) // count]
        style = [f"--d:{x / WIDTH * .7:.2f}s;--c:{colours[level]};--w:{colours[max(level, 2)]}"]
        for n, word in enumerate(words):
            wx, wy = word[i * len(word) // count]
            style.append(f"--t{n}:translate({wx - x - SIZE / 2:.1f}px,{wy - y - SIZE / 2:.1f}px) scale({WORD_SCALE})")
        moving.append(f'<rect class="b" x="{x:.1f}" y="{y:.1f}" width="{SIZE}" height="{SIZE}" rx="2" '
                      f'fill="{colours[level]}" style="{";".join(style)}"/>')

    frames = "".join(f"{start}%,{end}%{{transform:var(--t{n});fill:var(--w)}}" for n, (start, end) in enumerate(HOLDS))
    home = "transform:none;fill:var(--c)"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="My commits from the last year. The boxes move to spell build, ship, repeat.">
<style>
.b{{transform-box:fill-box;transform-origin:center;animation:b {LOOP}s cubic-bezier(.65,0,.25,1) var(--d) infinite both}}
.e{{animation:e {LOOP}s ease-in-out infinite both}}
@keyframes b{{0%,14%{{{home}}}{frames}{BACK}%,100%{{{home}}}}}
@keyframes e{{0%,14%{{opacity:1}}20%,85%{{opacity:0}}94%,100%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.b,.e{{animation:none}}}}
</style>
<g class="e" fill="{colours[0]}">{"".join(empty)}</g>
{"".join(moving)}
</svg>
'''


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    days = fetch_days()
    for theme, colours in COLOURS.items():
        (out / f"commits-{theme}.svg").write_text(picture(days, colours), encoding="utf-8", newline="\n")
    print(f"Wrote {out}, {sum(1 for d in days if d[2])} days with commits")


if __name__ == "__main__":
    main()
