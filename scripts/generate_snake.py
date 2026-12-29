"""Generate an animated contribution-graph snake SVG that grows as it eats.

Replacement for Platane/snk: the snake starts 4 cells long and gains one cell
for every contribution day it eats, then returns to its starting pose and loops.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

USERNAME = "RyanLinDev"
API = "https://api.github.com/graphql"
CELL = 16
STEP_MS = 65
EPS = 0.01  # percentage points, makes colour/opacity switches instantaneous

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection {
    contributionCalendar {
      weeks { contributionDays { date contributionCount contributionLevel weekday } }
    }
  }
} }"""

LEVELS = {"FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

THEMES = {
    "dark": dict(empty="#161b22", border="#ffffff0d", snake="#38bdf8",
                 levels={1: "#0e4429", 2: "#006d32", 3: "#26a641", 4: "#39d353"}),
    "light": dict(empty="#ebedf0", border="#1b1f230a", snake="#0284c7",
                  levels={1: "#9be9a8", 2: "#40c463", 3: "#30a14e", 4: "#216e39"}),
}


def fetch_weeks(token, username=USERNAME):
    body = json.dumps({"query": QUERY, "variables": {"login": username}}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "profile-snake-generator",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError("; ".join(e.get("message", str(e)) for e in payload["errors"]))
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def build_cells(weeks):
    """(col, row, level) for every day of the calendar; row 0 = Sunday."""
    cells = []
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            cells.append((col, int(day["weekday"]), LEVELS.get(day["contributionLevel"], 0)))
    return cells


def sweep_range(cells):
    """Column range [c0, c1] to sweep: covers every contribution, at least 4 wide."""
    width = max((col for col, _, _ in cells), default=0) + 1
    colored = [col for col, _, level in cells if level > 0]
    c0, c1 = (min(colored), max(colored)) if colored else (0, width - 1)
    while c1 - c0 + 1 < 4:
        if c0 > 0:
            c0 -= 1
        elif c1 < width - 1:
            c1 += 1
        else:
            break
    return c0, c1


def build_tour(c0, c1):
    """Head positions P(-3)..P(N); index t maps to path[t + 3].

    Serpentine sweep over columns c0..c1, then back along the right margin and
    row -1, so the final pose equals the initial one.
    """
    m = c1 - c0 + 1
    path = [(c0 + 3, -1), (c0 + 2, -1), (c0 + 1, -1), (c0, -1)]
    for j in range(m):
        rows = range(7) if j % 2 == 0 else range(6, -1, -1)
        for row in rows:
            path.append((c0 + j, row))
    end_row = 6 if m % 2 else 0
    path.append((c1 + 1, end_row))
    for row in range(end_row - 1, -2, -1):
        path.append((c1 + 1, row))
    for col in range(c1, c0 - 1, -1):
        path.append((col, -1))
    return path


def eat_time(col, row, c0):
    """Step at which the head reaches (col, row) during the sweep."""
    j = col - c0
    return 1 + 7 * j + (row if j % 2 == 0 else 6 - row)


def schedule(cells, c0):
    """Coloured cells ordered by eat step: (step, col, row, level)."""
    colored = [(col, row, level) for col, row, level in cells if level > 0]
    return sorted((eat_time(col, row, c0), col, row, level) for col, row, level in colored)


def compress(points):
    """Drop points that sit on the straight line between their neighbours."""
    out = []
    for i, point in enumerate(points):
        if i == 0 or i == len(points) - 1:
            out.append(point)
            continue
        prev, nxt = points[i - 1], points[i + 1]
        if abs((prev[1] + nxt[1]) / 2 - point[1]) < 0.01 and abs((prev[2] + nxt[2]) / 2 - point[2]) < 0.01:
            continue
        out.append(point)
    return out


def pct(t, n):
    return t * 100.0 / n


def transform(x, y):
    return f"transform:translate({x * CELL}px,{y * CELL}px)"


def segment_size(i, total):
    i_max = min(4, total)
    u = (1 - min(i, i_max) / i_max) ** 2
    return 9.6 + u * 4.8


def build_svg(cells, c0, c1, theme, step_ms=STEP_MS):
    path = build_tour(c0, c1)
    n = len(path) - 4
    eats = schedule(cells, c0)
    total_seg = 4 + len(eats)
    duration = n * step_ms
    weeks = max(col for col, _, _ in cells) + 1
    vb_x, vb_y = -CELL, -CELL
    vb_w = (max(weeks, c1 + 2) + 1) * CELL
    vb_h = 9 * CELL

    css = [":root{" + f"--ce:{theme['empty']};--cb:{theme['border']};--cs:{theme['snake']};" +
           "".join(f"--c{k}:{theme['levels'][k]};" for k in range(1, 5)) + "}",
           f".c{{fill:var(--ce);stroke:var(--cb);stroke-width:1px;shape-rendering:geometricPrecision;"
           f"animation-duration:{duration}ms;animation-timing-function:linear;animation-iteration-count:infinite}}",
           f".s{{fill:var(--cs);shape-rendering:geometricPrecision;"
           f"animation-duration:{duration}ms;animation-timing-function:linear;animation-iteration-count:infinite}}"]
    body = []

    eat_index = {(col, row): k for k, (_, col, row, _) in enumerate(eats)}
    for col, row, level in cells:
        cls = "c"
        if level > 0:
            k = eat_index[(col, row)]
            cls = f"c c{k}"
            p = pct(eats[k][0], n)
            css.append(f"@keyframes c{k}{{0%,{p - EPS:.3f}%{{fill:var(--c{level})}}"
                       f"{p + EPS:.3f}%,100%{{fill:var(--ce)}}}}")
            css.append(f".c.c{k}{{fill:var(--c{level});animation-name:c{k}}}")
        body.append(f'<rect class="{cls}" x="{col * CELL + 2}" y="{row * CELL + 2}" width="12" height="12" rx="2" ry="2"/>')

    for i in range(total_seg):
        t0 = 0 if i < 4 else eats[i - 4][0]
        points = [(t, *path[t - i + 3]) for t in range(t0, n + 1)]
        frames = "".join(f"{pct(t, n):.3f}%{{{transform(x, y)}}}" for t, x, y in compress(points))
        size = segment_size(i, total_seg)
        margin = (CELL - size) / 2
        radius = min(4.5, size / 3)
        base = transform(*path[t0 - i + 3])
        css.append(f"@keyframes s{i}{{{frames}}}")
        if i < 4:
            css.append(f".s.s{i}{{{base};animation-name:s{i}}}")
        else:
            pb, pa = pct(t0, n) - EPS, pct(t0, n) + EPS
            css.append(f"@keyframes v{i}{{0%,{pb:.3f}%{{opacity:0}}{pa:.3f}%,100%{{opacity:1}}}}")
            css.append(f".s.s{i}{{{base};animation-name:s{i},v{i}}}")
        body.append(f'<rect class="s s{i}" x="{margin:.1f}" y="{margin:.1f}" width="{size:.1f}" '
                    f'height="{size:.1f}" rx="{radius:.1f}" ry="{radius:.1f}"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x} {vb_y} {vb_w} {vb_h}" '
            f'width="{vb_w}" height="{vb_h}"><style>{"".join(css)}</style>{"".join(body)}</svg>')


def generate(weeks, out_dir="dist"):
    cells = build_cells(weeks)
    c0, c1 = sweep_range(cells)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "github-contribution-grid-snake.svg").write_text(
        build_svg(cells, c0, c1, THEMES["light"]), encoding="utf-8")
    (out / "github-contribution-grid-snake-dark.svg").write_text(
        build_svg(cells, c0, c1, THEMES["dark"]), encoding="utf-8")


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("PROFILE_TOKEN")
    if not token:
        sys.exit("set GITHUB_TOKEN or PROFILE_TOKEN")
    generate(fetch_weeks(token))
    print("wrote dist/github-contribution-grid-snake{,-dark}.svg")
