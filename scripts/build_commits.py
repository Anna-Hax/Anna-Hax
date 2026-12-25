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
        x = min(max(x, 4), WIDTH - SIZE - 4)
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
    piled = settle([x + rng.uniform(-16, 16) for x, _, _ in boxes], rng)
    centre = sum(p[0] for p in piled) / max(len(piled), 1)
    thrown = settle([rng.uniform(0, WIDTH) for _ in boxes], rng)

    moving = []
    for (x, y, level), pile, throw in zip(boxes, piled, thrown):
        near = max(0.0, 1 - abs(pile[0] - centre) / WIDTH)
        peak = rng.uniform(10, 60 + 110 * (1 - near))
        spin = throw[2] + rng.choice([-360, 360])
        style = (f"--d:{rng.uniform(0, .45):.2f}s;--px:{pile[0] - x:.0f}px;--py:{pile[1] - y:.1f}px;--pr:{pile[2]:.0f}deg;"
                 f"--mx:{(pile[0] + throw[0]) / 2 - x:.0f}px;--my:{peak - y:.0f}px;"
                 f"--bx:{throw[0] - x:.0f}px;--by:{throw[1] - y:.1f}px;--br:{spin:.0f}deg")
        moving.append(f'<g class="x" style="{style}"><rect class="y" x="{x:.1f}" y="{y:.1f}" '
                      f'width="{SIZE}" height="{SIZE}" rx="2" fill="{colours[level]}"/></g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="My commits from the last year falling into a pile and blasting apart">
<style>
.x{{animation:x 14s var(--d) infinite both}}
.y{{transform-box:fill-box;transform-origin:center;animation:y 14s var(--d) infinite both}}
@keyframes x{{
0%,14%{{transform:translateX(0);animation-timing-function:linear}}
22%,46%{{transform:translateX(var(--px));animation-timing-function:cubic-bezier(.1,.6,.5,1)}}
58%,76%{{transform:translateX(var(--bx));animation-timing-function:ease-in-out}}
88%,100%{{transform:translateX(0)}}}}
@keyframes y{{
0%,14%{{transform:translateY(0) rotate(0);animation-timing-function:cubic-bezier(.5,0,.9,.6)}}
20%{{transform:translateY(var(--py)) rotate(var(--pr));animation-timing-function:ease-out}}
21.3%{{transform:translateY(calc(var(--py) - 9px)) rotate(var(--pr));animation-timing-function:ease-in}}
22.600%,46%{{transform:translateY(var(--py)) rotate(var(--pr));animation-timing-function:cubic-bezier(.1,.7,.4,1)}}
50.500%{{transform:translateY(var(--my)) rotate(calc(var(--br) / 2));animation-timing-function:cubic-bezier(.5,0,.9,.6)}}
58%,76%{{transform:translateY(var(--by)) rotate(var(--br));animation-timing-function:ease-in-out}}
88%,100%{{transform:translateY(0) rotate(0)}}}}
@media (prefers-reduced-motion:reduce){{.x,.y{{animation:none}}}}
</style>
<g fill="{colours[0]}">{"".join(empty)}</g>
{"".join(moving)}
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
