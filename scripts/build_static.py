#!/usr/bin/env python3
"""Generate the static sections of the minimalist black profile: hero, mission, projects, stack.

Edit the DATA blocks below, then run:  python scripts/build_static.py
The hero embeds data/avatar.txt (a data URI refreshed from the live GitHub avatar
by scripts/update_metrics.py).
"""
from pathlib import Path

from svgkit import C, W, header, label, rule, svg, text, tw, wrap_inline

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

HANDLE = "wilson-byte-vc"
NAME = "Wilson"
ROLE = "Full-Stack Developer & Systems Builder"
TAGS = ["Full-stack web", "AI agent workflows", "3D CAD & prototyping", "Cybersecurity lab"]

MISSIONS = [
    {"title": "CCTV Camera Finder", "tag": "Python  /  Recon  /  OSINT",
     "lines": ["Finds exposed IP cameras on networks you own,", "via local WLAN scan + Shodan lookups. Read-only."],
     "milestone": "v1 shipped, tested on my own LAN", "next": "tunable --timeout flag"},
    {"title": "Cybersecurity Lab", "tag": "10 categories  /  96 project slots",
     "lines": ["Hands-on lab where each security topic gets", "a small working tool, built one at a time."],
     "milestone": "mapped, first tools live", "next": "more tools per category"},
]

PROJECTS = [
    {"title": "Tyre Shop Management & E-Commerce", "tags": "Full-stack  /  Inventory  /  Invoicing  /  E-commerce",
     "lines": ["End-to-end platform for a real shop: inventory, invoicing,", "profit tracking and customer workflows."]},
    {"title": "MMU Community Platform", "tags": "Web app  /  Real-time  /  AI matching  /  Maps",
     "lines": ["Multi-feature community web app with real-time,", "AI-assisted matching and map modules."]},
    {"title": "Stress-Management Interface", "tags": "Hackathon  /  UI-UX  /  Prototype",
     "lines": ["Hackathon prototype: an interactive interface", "built around stress management."]},
    {"title": "3D-Printed Automotive Parts", "tags": "3D CAD  /  3D printing  /  Automotive",
     "lines": ["Bridges digital CAD modelling and the physical assembly", "of 3D-printed automotive components."]},
]

STACK = [
    ("Backend & Data", ["Python", "Django", "Flask", "PostgreSQL", "Supabase / Neon", "SQLite", "HTMX"]),
    ("Frontend & UI", ["React", "TypeScript", "CSS", "Figma"]),
    ("DevOps / Cloud / AI", ["WSL", "tmux", "Git worktrees", "Render", "Vercel", "Codex CLI", "AI agents"]),
    ("Design & Hardware", ["3D CAD modelling", "3D printing", "Generative assets"]),
]


def avatar_uri():
    f = ROOT / "data" / "avatar.txt"
    return f.read_text().strip() if f.exists() else ""


def hero(avatar=None):
    avatar = avatar_uri() if avatar is None else avatar
    H = 250
    cx, cy, r = 96, 100, 54
    b = [f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>']
    if avatar:
        b.append(
            f'<image class="fade" href="{avatar}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>'
        )
    else:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["track"]}"/>' + text(cx, cy + 14, "W", 44, C["text"], 600, anchor="middle"))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#333333" stroke-width="1.5"/>')

    tx = 180
    b.append(text(tx, 92, NAME, 42, C["text"], 600, -0.5, delay=0.1))
    b.append(text(tx, 120, ROLE, 16, C["body"], delay=0.2))
    b.append(text(tx, 146, "@" + HANDLE, 14, C["mute"], delay=0.3))

    status = "Currently building"
    b.append(f'<circle cx="{W - 40 - tw(status, 13) - 14:.1f}" cy="50.5" r="3.5" fill="{C["text"]}"/>')
    b.append(text(W - 40, 55, status, 13, C["body"], anchor="end", delay=0.2))

    b.append(rule(194))
    b.append(text(40, 224, "  ·  ".join(TAGS), 14, C["body"], delay=0.4))
    return svg(H, f"{NAME} - profile header", f"{NAME} (@{HANDLE}), {ROLE}. Currently building.", "\n".join(b))


def mission():
    y0, rh = 62, 132
    H = y0 + len(MISSIONS) * rh + 14
    b = [header("Active builds", "currently working on")]
    for i, m in enumerate(MISSIONS):
        y = y0 + i * rh
        d = 0.1 + i * 0.15
        if i:
            b.append(rule(y))
        b.append(text(40, y + 40, m["title"], 18, C["text"], 600, delay=d))
        b.append(text(40, y + 62, m["tag"], 13, C["mute"], delay=d))
        for j, ln in enumerate(m["lines"]):
            b.append(text(40, y + 92 + j * 21, ln, 13.5, C["body"], delay=d + 0.05))
        rx = 424
        b.append(label(rx, y + 42, "Milestone", d))
        b.append(text(rx, y + 63, m["milestone"], 14, C["text"], delay=d))
        b.append(label(rx, y + 94, "Next", d))
        b.append(text(rx, y + 115, m["next"], 14, C["body"], delay=d))
    return svg(H, "Active builds", "Two active projects: CCTV Camera Finder and the Cybersecurity Lab.", "\n".join(b))


def projects():
    y0, rh = 62, 132
    H = y0 + len(PROJECTS) * rh + 14
    b = [header("Featured projects", "proof of effort")]
    for i, p in enumerate(PROJECTS):
        y = y0 + i * rh
        d = 0.1 + i * 0.1
        if i:
            b.append(rule(y))
        b.append(text(40, y + 46, f"{i+1:02d}", 14, C["mute"], 600, 1, delay=d))
        b.append(text(88, y + 46, p["title"], 18, C["text"], 600, delay=d))
        b.append(text(88, y + 68, p["tags"], 12.5, C["mute"], delay=d))
        for j, ln in enumerate(p["lines"]):
            b.append(text(88, y + 94 + j * 21, ln, 13.5, C["body"], delay=d + 0.05))
    return svg(H, "Featured projects", "Four builds: tyre shop system, MMU community platform, stress-management interface, 3D-printed automotive parts.", "\n".join(b))


def stack():
    y0, colw, lh = 62, 300, 24
    groups = [(t, wrap_inline(items, colw, 14)) for t, items in STACK]
    heights = [38 + len(ls) * lh + 26 for _, ls in groups]
    rows = [max(heights[0], heights[1]), max(heights[2], heights[3])]
    H = y0 + rows[0] + rows[1] + 4
    b = [header("Tech stack", "grouped by layer")]
    for i, (title, lines) in enumerate(groups):
        x = 40 + (i % 2) * 340
        y = y0 + (0 if i < 2 else rows[0])
        d = 0.1 + i * 0.1
        b.append(label(x, y + 34, title, d))
        for j, ln in enumerate(lines):
            b.append(text(x, y + 64 + j * lh, ln, 14, C["text"], delay=d + 0.05))
    return svg(H, "Tech stack", "Tools grouped into backend and data, frontend and UI, devops cloud and AI, design and hardware.", "\n".join(b))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in (("hero", hero), ("mission", mission), ("projects", projects), ("stack", stack)):
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", f"assets/{name}.svg")
