"""Builds the falling commits picture and the page you can click on.

Usage: python scripts/build_commits.py OUTPUT_FOLDER
Needs GITHUB_TOKEN, which the workflow provides.
"""
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

USER = "Anna-Hax"
ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLOURS = {
    "dark": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    "light": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
}
STEP, SIZE, LEFT, TOP, WIDTH, HEIGHT = 15.6, 12, 11, 8, 846, 230
FLOOR = HEIGHT - 6
LOOP = 20  # seconds
# Where each blast goes off (share of the width) and when (percent of the loop).
BLASTS = [(0.8, 24), (0.28, 40), (0.55, 56)]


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


def settle(xs, rng):
    """Drops boxes one by one and returns where each comes to rest."""
    ground, spots = [0.0] * (WIDTH + 1), []
    for x in xs:
        right = WIDTH - SIZE - 4
        if x < 4:  # bounce back off the walls
            x = 4 + (4 - x) * 0.8
        elif x > right:
            x = right - (x - right) * 0.8
        x = min(max(x, 4), right)
        span = range(int(x), int(x) + SIZE + 1)
        height = max(ground[i] for i in span)
        for i in span:
            ground[i] = height + SIZE + 0.5
        spots.append((x, FLOOR - height - SIZE, rng.choice([-90, 0, 90, 180]) + rng.uniform(-7, 7)))
    return spots


def picture(days, colours):
    rng = random.Random(7)
    empty, boxes = [], []
    for week, weekday, level in days:
        x, y = LEFT + week * STEP, TOP + weekday * STEP
        empty.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{SIZE}" height="{SIZE}" rx="2"/>')
        if level:
            boxes.append((x, y, level))
    boxes.sort(key=lambda box: -box[1])
    stops = [settle([x + rng.uniform(-16, 16) for x, _, _ in boxes], rng)]
    peaks = []
    for share, _ in BLASTS:
        spot, targets, heights = share * WIDTH, [], []
        for x, y, _ in stops[-1]:
            power = max(0.0, 1 - abs(x - spot) / (WIDTH * 0.6))
            side = 1 if x >= spot else -1
            targets.append(x + power * (side * rng.uniform(20, 170) + rng.uniform(-190, 190)))
            heights.append(max(6, y - 8 - power * rng.uniform(70, 230)))
        stops.append(settle(targets, rng))
        peaks.append(heights)

    moving = []
    for i, (x, y, level) in enumerate(boxes):
        turn, style = 0, [f"--d:{rng.uniform(0, .2):.2f}s"]
        for n, stop in enumerate(stops):
            px, py, angle = stop[i]
            if n:
                turn += rng.choice([-360, 360])
                style.append(f"--h{n}:{peaks[n - 1][i] - y:.0f}px")
            style.append(f"--x{n}:{px - x:.0f}px;--y{n}:{py - y:.1f}px;--r{n}:{turn + angle:.0f}deg")
        moving.append(f'<g class="x" style="{";".join(style)}"><rect class="y" x="{x:.1f}" y="{y:.1f}" '
                      f'width="{SIZE}" height="{SIZE}" rx="2" fill="{colours[level]}"/></g>')

    x_frames, y_frames, rings = [], [], []
    for n, (share, at) in enumerate(BLASTS, 1):
        was = n - 1
        x_frames.append(f"{at}%{{transform:translateX(var(--x{was}));animation-timing-function:cubic-bezier(.1,.6,.5,1)}}"
                        f"{at + 8}%{{transform:translateX(var(--x{n}))}}")
        y_frames.append(f"{at}%{{transform:translateY(var(--y{was})) rotate(var(--r{was}));animation-timing-function:cubic-bezier(.1,.7,.4,1)}}"
                        f"{at + 3}%{{transform:translateY(var(--h{n})) rotate(calc((var(--r{was}) + var(--r{n})) / 2));animation-timing-function:cubic-bezier(.5,0,.9,.6)}}"
                        f"{at + 8}%{{transform:translateY(var(--y{n})) rotate(var(--r{n}))}}")
        rings.append(f'<circle class="ring" cx="{share * WIDTH:.0f}" cy="{FLOOR - 8}" r="70" '
                     f'style="animation-delay:{(at - 24) * LOOP / 100:.1f}s"/>')
    last = len(BLASTS)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="My commits from the last year falling into a pile and blasting apart">
<style>
.x{{animation:x {LOOP}s var(--d) infinite both}}
.y{{transform-box:fill-box;transform-origin:center;animation:y {LOOP}s var(--d) infinite both}}
.ring{{fill:none;stroke:#8d96a0;opacity:0;transform-box:fill-box;transform-origin:center;animation:ring {LOOP}s infinite both}}
@keyframes x{{0%,8%{{transform:translateX(0)}}14%{{transform:translateX(var(--x0))}}{"".join(x_frames)}76%{{transform:translateX(var(--x{last}));animation-timing-function:ease-in-out}}84%,100%{{transform:translateX(0)}}}}
@keyframes y{{0%,8%{{transform:translateY(0) rotate(0);animation-timing-function:cubic-bezier(.5,0,.9,.6)}}12%{{transform:translateY(var(--y0)) rotate(var(--r0));animation-timing-function:ease-out}}13%{{transform:translateY(calc(var(--y0) - 9px)) rotate(var(--r0));animation-timing-function:ease-in}}14%{{transform:translateY(var(--y0)) rotate(var(--r0))}}{"".join(y_frames)}76%{{transform:translateY(var(--y{last})) rotate(var(--r{last}));animation-timing-function:ease-in-out}}84%,100%{{transform:translateY(0) rotate(0)}}}}
@keyframes ring{{0%,23.900%{{opacity:0;transform:scale(.1)}}24%{{opacity:.6;transform:scale(.1);animation-timing-function:ease-out}}27%,100%{{opacity:0;transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{.x,.y,.ring{{animation:none}}}}
</style>
<g fill="{colours[0]}">{"".join(empty)}</g>
{"".join(moving)}{"".join(rings)}
</svg>
'''


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    days = fetch_days()
    for theme, colours in COLOURS.items():
        (out / f"commits-{theme}.svg").write_text(picture(days, colours), encoding="utf-8", newline="\n")
    page = (ROOT / "commits" / "index.html").read_text(encoding="utf-8")
    if "/*DAYS*/[]" not in page:
        raise SystemExit("commits/index.html has no place for the commit data")
    page = page.replace("/*DAYS*/[]", json.dumps(days, separators=(",", ":")))
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {out}, {sum(1 for d in days if d[2])} days with commits")


if __name__ == "__main__":
    main()
