#!/usr/bin/env python3
"""Fetch live GitHub data; render assets/metrics.svg and refresh the hero avatar.

Usage:  GITHUB_TOKEN=<token> python scripts/update_metrics.py
Env:    GH_USER (default: wilson-byte-vc)
"""
import base64
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from build_static import hero
from svgkit import C, HOLD, T, T0, W, count_text, grow_rect, header, label, rule, svg, text

ROOT = Path(__file__).resolve().parent.parent
USER = os.environ.get("GH_USER", "wilson-byte-vc")
TOKEN = os.environ.get("GITHUB_TOKEN")

MILESTONES = ["CodeNection '26 hackathon", "CCTV Finder v1 shipped", "Security lab mapped"]


def api(path, body=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "User-Agent": "profile-metrics"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_avatar():
    with urllib.request.urlopen(f"https://github.com/{USER}.png?size=240", timeout=30) as r:
        mime = r.headers.get_content_type()
        return f"data:{mime};base64," + base64.b64encode(r.read()).decode()


def fetch():
    q = """query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}}}"""
    u = api("/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = sorted((d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"])

    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-52:]

    best = run = 0
    for _, n in days:
        run = run + 1 if n > 0 else 0
        best = max(best, run)
    i = len(days) - 1
    if days and days[i][1] == 0:
        i -= 1
    current = 0
    while i >= 0 and days[i][1] > 0:
        current += 1
        i -= 1

    langs = {}
    for r in api(f"/users/{USER}/repos?per_page=100&type=owner"):
        if r["fork"]:
            continue
        for k, v in api(r["languages_url"].replace("https://api.github.com", "")).items():
            langs[k] = langs.get(k, 0) + v
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    return {
        "date": date.today().isoformat(),
        "contributions": cal["totalContributions"],
        "current_streak": current,
        "longest_streak": best,
        "public_repos": u["repositories"]["totalCount"],
        "weekly": weekly,
        "days": [[d, c] for d, c in days],
        "languages": [[k, round(100 * v / total, 1)] for k, v in top],
    }


HEAT_COLORS = ["#151515", "#3a3a3a", "#6b6b6b", "#a9a9a9", "#ffffff"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def heatmap(days, top):
    """GitHub-style daily grid. Columns reveal left to right on the shared 10s loop (CSS keyframes per column).
    Returns (svg_parts, css, bottom_y)."""
    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # Sunday = 0
    cols = (len(days) - 1 + offset) // 7 + 1
    x0 = 70
    pitch = (W - 40 - x0) / cols
    size = pitch - 2.2
    nz = sorted(c for _, c in days if c)
    q = lambda f: nz[min(len(nz) - 1, int(len(nz) * f))] if nz else 1
    t1, t2, t3 = q(0.25), q(0.5), q(0.75)
    lvl = lambda c: 0 if c == 0 else 1 if c <= t1 else 2 if c <= t2 else 3 if c <= t3 else 4

    gy = top + 22
    columns = [[] for _ in range(cols)]
    parts, last_month, last_col = [], -1, -9
    for idx, (ds, c) in enumerate(days):
        pos = idx + offset
        col, dow = pos // 7, pos % 7
        dt = date.fromisoformat(ds)
        if (idx == 0 or dt.day <= 7) and dt.month != last_month and col - last_col >= 3 and col <= cols - 3:
            parts.append(text(x0 + col * pitch, top + 10, MONTHS[dt.month - 1], 11.5, C["mute"], delay=0.4))
            last_month, last_col = dt.month, col
        columns[col].append(
            f'<rect x="{x0 + col * pitch:.2f}" y="{gy + dow * pitch:.2f}" width="{size:.2f}" height="{size:.2f}" rx="2" '
            f'fill="{HEAT_COLORS[lvl(c)]}"><title>{c} contribution{"" if c == 1 else "s"} on {ds}</title></rect>'
        )
    for name, r in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        parts.append(text(40, gy + r * pitch + size * 0.8, name, 11.5, C["mute"], delay=0.4))

    span = 4.0  # seconds for the sweep to cross the grid
    css = ".hc{opacity:0;animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:linear}" % T
    for k, cells in enumerate(columns):
        a = (T0 + span * k / cols) / T * 100
        b = a + 3.0
        css += "@keyframes h%d{0%%,%.2f%%{opacity:0}%.2f%%,%.2f%%{opacity:1}100%%{opacity:0}}" % (k, a, b, HOLD / T * 100)
        parts.append(f'<g class="hc" style="animation-name:h{k}">{"".join(cells)}</g>')
    css += "@media (prefers-reduced-motion:reduce){.hc{animation:none;opacity:1}}"

    bottom = gy + 7 * pitch
    parts.append(text(x0, bottom + 24, f"busiest day: {max(c for _, c in days)} contributions", 12, C["mute"], delay=0.5))
    lx = W - 40
    parts.append(text(lx, bottom + 24, "More", 12, C["mute"], anchor="end", delay=0.5))
    for i in range(5):
        parts.append(f'<rect x="{lx - 46 - (4 - i) * 14:.1f}" y="{bottom + 14:.1f}" width="10" height="10" rx="2" fill="{HEAT_COLORS[i]}"/>')
    parts.append(text(lx - 46 - 4 * 14 - 8, bottom + 24, "Less", 12, C["mute"], anchor="end", delay=0.5))
    return parts, css, bottom + 24


def render(d):
    y0 = 62
    b = [header("Engineering metrics", f"live from GitHub  /  synced {d['date']}")]
    tiles = [
        (d["contributions"], "Contributions", "past 12 months"),
        (d["current_streak"], "Current streak", "days in a row"),
        (d["longest_streak"], "Longest streak", "best in 12 months"),
        (d["public_repos"], "Public repos", "on GitHub"),
    ]
    for i, (val, name, sub) in enumerate(tiles):
        x = 40 + i * 165
        b.append(count_text(x, y0 + 62, val, 40, C["text"], 600, spacing=-0.5, delay=i * 0.1))
        b.append(text(x, y0 + 88, name, 14, C["body"], delay=0.1 + i * 0.08))
        b.append(text(x, y0 + 107, sub, 12.5, C["mute"], delay=0.1 + i * 0.08))

    wy = y0 + 134
    b.append(rule(wy))
    b.append(label(40, wy + 36, "Contribution activity  /  last 12 months", 0.3))
    heat_parts, heat_css, heat_bottom = heatmap([tuple(x) for x in d["days"]], wy + 52)
    b.extend(heat_parts)

    ly = heat_bottom + 22
    b.append(rule(ly))
    b.append(label(40, ly + 36, "Languages by code volume", 0.5))
    langs = d["languages"] or [["no public code yet", 0]]
    bx, track = 190, 380
    for j, (name, pct) in enumerate(langs):
        ry = ly + 72 + j * 30
        b.append(text(40, ry, name, 14, C["text"], delay=0.5 + j * 0.05))
        b.append(f'<rect x="{bx}" y="{ry-9}" width="{track}" height="4" rx="2" fill="{C["track"]}"/>')
        b.append(grow_rect(bx, ry - 9, max(3, track * pct / 100), 4, C["text"], 2, delay=j * 0.12))
        b.append(count_text(W - 40, ry, pct, 14, C["body"], 400, "end", decimals=1, suffix="%", delay=j * 0.12))

    my = ly + 72 + len(langs) * 30 + 6
    b.append(rule(my))
    b.append(label(40, my + 36, "Milestones", 0.7))
    b.append(text(40, my + 64, "  \u00b7  ".join(MILESTONES), 14, C["text"], delay=0.8))
    H = my + 64 + 28
    return svg(H, "Engineering metrics", "Live GitHub contribution and language metrics, animating on a loop.", "\n".join(b), heat_css)


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("Set GITHUB_TOKEN (locally: GITHUB_TOKEN=$(gh auth token))")
    data = fetch()
    avatar = fetch_avatar()
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "avatar.txt").write_text(avatar + "\n", encoding="utf-8")
    (ROOT / "assets" / "hero.svg").write_text(hero(avatar), encoding="utf-8")
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "metrics.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (ROOT / "assets" / "metrics.svg").write_text(render(data), encoding="utf-8")
    print("wrote assets/metrics.svg", data)
