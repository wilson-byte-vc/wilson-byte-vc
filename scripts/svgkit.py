"""Shared building blocks for the minimalist black profile SVGs (pure SVG, no JS)."""
from xml.sax.saxutils import escape as esc

W = 720
C = {"bg": "#000000", "line": "#242424", "text": "#FFFFFF", "body": "#C8C8C8", "mute": "#8A8A8A", "track": "#1E1E1E"}
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"

_CSS = """
.fade{opacity:0;animation:fade .6s ease-out forwards}
@keyframes fade{to{opacity:1}}
.bar{transform:scaleX(0);animation:bar 1s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes bar{to{transform:scaleX(1)}}
.rm{display:none}
@media (prefers-reduced-motion:reduce){.fade{animation:none;opacity:1}.bar{animation:none;transform:none}.live{display:none}.rm{display:inline}}
"""


def tw(s, size, spacing=0.0):
    return len(s) * (size * 0.54 + spacing)


def svg(h, title, desc, body, extra_css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'role="img" aria-labelledby="t d">\n<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>\n'
        f'<defs><style>{_CSS}{extra_css}</style></defs>\n'
        f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{C["bg"]}" stroke="{C["line"]}"/>\n'
        f'{body}\n</svg>\n'
    )


def text(x, y, s, size=14, fill=None, weight=400, spacing=0, anchor="start", delay=None, extra=""):
    fill = fill or C["body"]
    cls = ' class="fade"' if delay is not None else ""
    st = f' style="animation-delay:{delay}s"' if delay is not None else ""
    an = f' text-anchor="{anchor}"' if anchor != "start" else ""
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}"{sp}{an}{cls}{st}{extra}>{esc(s)}</text>'
    )


def rule(y, x1=40, x2=W - 40):
    return f'<path d="M{x1} {y}H{x2}" stroke="{C["line"]}"/>'


def label(x, y, s, delay=0.0, anchor="start"):
    return text(x, y, s.upper(), 12, C["mute"], 600, 1.6, anchor, delay)


def header(title, right=""):
    out = label(40, 48, title)
    if right:
        out += text(W - 40, 48, right, 12.5, C["mute"], 400, 0, "end", 0.0)
    return out + rule(62)


def wrap_inline(items, width, size=14, sep="  ·  "):
    lines, cur = [], ""
    for it in items:
        trial = it if not cur else cur + sep + it
        if cur and tw(trial, size) > width:
            lines.append(cur)
            cur = it
        else:
            cur = trial
    return lines + ([cur] if cur else [])


# ---- looping "progress" animations (SMIL, no JS) --------------------------
T = 10.0          # cycle length in seconds
T0, T1 = 0.3, 2.6  # count-up window
HOLD = 9.6        # values hold until here, then quickly reset for the next cycle


def _k(*v):
    return ";".join(f"{x:.4f}" for x in v)


def _ease(t):
    return 1 - (1 - t) ** 3


def live(animated, static):
    return f'<g class="live">{animated}</g><g class="rm">{static}</g>'


def count_text(x, y, final, size=14, fill=None, weight=400, anchor="start", decimals=0, suffix="", spacing=0, delay=0.0):
    """Number that counts up 0 -> final each cycle, as stacked frames shown in turn."""
    fill = fill or C["text"]
    steps = min(int(final), 30) if decimals == 0 else 16
    steps = max(steps, 1)
    fmt = lambda v: f"{v:,.{decimals}f}{suffix}"
    vals = []
    for k in range(steps + 1):
        v = final * _ease(k / steps)
        vals.append(round(v) if decimals == 0 else round(v, decimals))
    vals[-1] = round(final) if decimals == 0 else round(final, decimals)
    frames = []
    for k, v in enumerate(vals):
        if frames and frames[-1][0] == v:
            continue
        frames.append((v, 0.0 if k == 0 else T0 + delay + (T1 - T0) * k / steps))
    out = []
    for i, (v, st) in enumerate(frames):
        nxt = frames[i + 1][1] if i + 1 < len(frames) else HOLD
        if i == 0 and len(frames) == 1:
            anim, base = "", 1
        elif i == 0:
            anim = (f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" calcMode="discrete" '
                    f'keyTimes="{_k(0, nxt/T, HOLD/T, 1)}" values="1;0;1;1"/>')
            base = 1
        else:
            anim = (f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" calcMode="discrete" '
                    f'keyTimes="{_k(0, st/T, nxt/T, 1)}" values="0;1;0;0"/>')
            base = 0
        t = text(x, y, fmt(v), size, fill, weight, spacing, anchor)
        out.append(t.replace(f'font-size="{size}"', f'opacity="{base}" font-size="{size}"', 1).replace("</text>", anim + "</text>"))
    static = text(x, y, fmt(vals[-1]), size, fill, weight, spacing, anchor)
    return live("".join(out), static)


def grow_rect(x, y, w, h, fill, rx=2, delay=0.0):
    """Horizontal bar growing from 0 -> w each cycle (eased), holding, then resetting."""
    a, b = (T0 + delay) / T, (T1 + delay) / T
    anim = (f'<animate attributeName="width" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="{_k(0, a, b, HOLD/T, 1)}" keySplines=".2 .8 .2 1;.2 .8 .2 1;0 0 1 1;.4 0 1 1" values="0;0;{w:.1f};{w:.1f};0"/>')
    return live(f'<rect x="{x}" y="{y}" width="0" height="{h}" rx="{rx}" fill="{fill}">{anim}</rect>',
                f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}"/>')


def grow_bar(x, base, w, h, fill, start, dur=0.6, opacity=1):
    """Vertical bar growing upward from the baseline, starting at `start` seconds."""
    a, b = start / T, min((start + dur) / T, HOLD / T - 0.001)
    kt = _k(0, a, b, HOLD / T, 1)
    ha = (f'<animate attributeName="height" dur="{T}s" repeatCount="indefinite" keyTimes="{kt}" values="0;0;{h:.1f};{h:.1f};0"/>')
    ya = (f'<animate attributeName="y" dur="{T}s" repeatCount="indefinite" keyTimes="{kt}" values="{base};{base};{base-h:.1f};{base-h:.1f};{base}"/>')
    return live(f'<rect x="{x:.1f}" y="{base}" width="{w:.1f}" height="0" rx="1.5" fill="{fill}" fill-opacity="{opacity}">{ha}{ya}</rect>',
                f'<rect x="{x:.1f}" y="{base-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.5" fill="{fill}" fill-opacity="{opacity}"/>')
