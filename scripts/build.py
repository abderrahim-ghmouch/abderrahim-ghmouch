#!/usr/bin/env python3
"""Generate dark & light monochrome SVG profile cards for abderrahim-ghmouch."""

import json
import math
import os
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta
from html import escape

USERNAME = "abderrahim-ghmouch"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, "data", "contributions.json")

FONT_SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SF Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

THEMES = {
    "dark": {
        "bg": "#111A17",
        "bg_alt": "#162420",
        "card_grad_a": "#0D1512",
        "card_grad_b": "#111A17",
        "card_grad_c": "#192B24",
        "border": "#23352F",
        "border_strong": "#335248",
        "text": "#F4F1E8",
        "muted": "#9AB0A7",
        "dim": "#637870",
        "accent": "#28B388",
        "pill_bg": "#163B30",
        "pill_border": "#335248",
        "wave": "#28B388",
        "wave_opacity": "0.14",
        "heat": ["#16221E", "#1B4B3C", "#217E61", "#28B388", "#E0B24C"],
        "area_top": "#28B388",
        "area_top_op": "0.24",
        "area_bot_op": "0.00",
        "grid": "#1C2A25",
    },
    "light": {
        "bg": "#F6FAF8",
        "bg_alt": "#EBF4F0",
        "card_grad_a": "#FFFFFF",
        "card_grad_b": "#F6FAF8",
        "card_grad_c": "#E6F1EC",
        "border": "#D2E0DA",
        "border_strong": "#9DB8AE",
        "text": "#0E221C",
        "muted": "#4C635B",
        "dim": "#7B9189",
        "accent": "#0F6D52",
        "pill_bg": "#D8EFE6",
        "pill_border": "#9DB8AE",
        "wave": "#0F6D52",
        "wave_opacity": "0.10",
        "heat": ["#E6EEEB", "#B8DCCF", "#65B096", "#0F6D52", "#B58117"],
        "area_top": "#0F6D52",
        "area_top_op": "0.16",
        "area_bot_op": "0.00",
        "grid": "#DDE7E2",
    },
}


def load_contributions():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if os.path.exists(DATA_FILE) and os.environ.get("REFRESH_DATA") != "1":
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    url = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-card-builder"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data


def compute_stats(contribs):
    total = sum(c["count"] for c in contribs)
    active_days = sum(1 for c in contribs if c["count"] > 0)
    peak = max((c["count"] for c in contribs), default=0)
    longest = 0
    cur = 0
    for c in contribs:
        if c["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    return total, active_days, peak, longest


def svg_switch(t, mode):
    is_dark = mode == "dark"
    dot_x = 24 if is_dark else 142
    dark_fill = t["accent"] if is_dark else t["dim"]
    light_fill = t["dim"] if is_dark else t["accent"]
    label_dark = "DARK"
    label_light = "LIGHT"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="260" height="40" viewBox="0 0 260 40" role="img" aria-label="Theme switcher">
  <style>
    .t {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 1.6px; font-weight: 600; }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
  </style>
  <rect x="1" y="1" width="258" height="38" rx="19" fill="{t['bg']}" stroke="{t['border_strong']}" stroke-width="1"/>
  <rect x="{8 if is_dark else 130}" y="6" width="122" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['border']}" stroke-width="1"/>
  <circle class="pulse" cx="{dot_x}" cy="20" r="3.5" fill="{t['accent']}"/>
  <text class="t" x="38" y="24" fill="{dark_fill}">{label_dark}</text>
  <text class="t" x="156" y="24" fill="{light_fill}">{label_light}</text>
</svg>
"""


def svg_hero(t, mode):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270" role="img" aria-label="Abderrahim Ghmouch - Software Developer">
  <defs>
    <linearGradient id="bg-{mode}" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="{t['card_grad_a']}"/>
      <stop offset="55%" stop-color="{t['card_grad_b']}"/>
      <stop offset="100%" stop-color="{t['card_grad_c']}"/>
    </linearGradient>
    <linearGradient id="strokeFade-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['wave']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['wave']}" stop-opacity="0.08"/>
    </linearGradient>
    <clipPath id="clipHero-{mode}">
      <rect x="1" y="1" width="898" height="268" rx="16"/>
    </clipPath>
  </defs>
  <style>
    .kicker {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2.2px; fill: {t['muted']}; font-weight: 500; }}
    .name {{ font-family: {FONT_SANS}; font-size: 46px; font-weight: 700; letter-spacing: -1.4px; fill: {t['text']}; }}
    .role {{ font-family: {FONT_SANS}; font-size: 19px; font-weight: 400; fill: {t['muted']}; }}
    .meta {{ font-family: {FONT_MONO}; font-size: 11.5px; fill: {t['dim']}; }}
    .badge {{ font-family: {FONT_MONO}; font-size: 10.5px; letter-spacing: 1.4px; fill: {t['text']}; font-weight: 600; }}
    .wave {{ stroke-dasharray: 980; stroke-dashoffset: 980; animation: draw 2.4s cubic-bezier(.22,.61,.36,1) forwards, breathe 7s ease-in-out 2.4s infinite; }}
    .wave2 {{ stroke-dasharray: 640; stroke-dashoffset: 640; animation: draw2 2.8s cubic-bezier(.22,.61,.36,1) 0.3s forwards; }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .fade1 {{ opacity: 0; animation: fadeUp 0.8s ease 0.15s forwards; }}
    .fade2 {{ opacity: 0; animation: fadeUp 0.8s ease 0.35s forwards; }}
    .fade3 {{ opacity: 0; animation: fadeUp 0.8s ease 0.55s forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes draw2 {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes breathe {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  </style>

  <rect x="1" y="1" width="898" height="268" rx="16" fill="url(#bg-{mode})" stroke="{t['border']}" stroke-width="1"/>

  <g clip-path="url(#clipHero-{mode})">
    <!-- Subtle editorial grid lines -->
    <line x1="620" y1="0" x2="620" y2="270" stroke="{t['border']}" stroke-width="1" opacity="0.45"/>
    <line x1="760" y1="0" x2="760" y2="270" stroke="{t['border']}" stroke-width="1" opacity="0.3"/>
    <!-- Organic monochrome signature wave echoing the profile banner -->
    <path class="wave" d="M 555 245 C 585 45, 650 30, 675 155 C 700 265, 745 140, 785 95 C 820 55, 855 150, 915 170"
          fill="none" stroke="url(#strokeFade-{mode})" stroke-width="26" stroke-linecap="round"/>
    <path class="wave2" d="M 540 215 C 595 95, 675 215, 745 120 C 795 52, 850 115, 920 75"
          fill="none" stroke="{t['wave']}" stroke-width="1.5" opacity="0.32" stroke-linecap="round"/>
  </g>

  <!-- Availability pill -->
  <g class="fade1">
    <rect x="48" y="40" width="212" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['border_strong']}" stroke-width="1"/>
    <circle class="pulse" cx="65" cy="54" r="4" fill="{t['accent']}"/>
    <text class="badge" x="78" y="58">OPEN TO OPPORTUNITIES</text>
  </g>

  <!-- Name & Role -->
  <g class="fade2">
    <text class="name" x="48" y="132">Abderrahim Ghmouch</text>
    <text class="role" x="48" y="168">Software Developer · Fullstack Web</text>
  </g>

  <!-- Contact row -->
  <g class="fade3">
    <line x1="48" y1="202" x2="520" y2="202" stroke="{t['border']}" stroke-width="1"/>
    <text class="meta" x="48" y="229">Casablanca, MA</text>
    <circle cx="164" cy="225" r="2" fill="{t['dim']}"/>
    <text class="meta" x="178" y="229">abderrahimghmouch47@gmail.com</text>
    <circle cx="408" cy="225" r="2" fill="{t['dim']}"/>
    <text class="meta" x="422" y="229">+212 658808598</text>
  </g>
</svg>
"""


def svg_about(t, mode, total_contribs, public_repos=40):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="178" viewBox="0 0 900 178" role="img" aria-label="About Abderrahim Ghmouch">
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .title {{ font-family: {FONT_SANS}; font-size: 16px; font-weight: 600; fill: {t['text']}; }}
    .body {{ font-family: {FONT_SANS}; font-size: 13.5px; fill: {t['muted']}; }}
    .num {{ font-family: {FONT_SANS}; font-size: 28px; font-weight: 700; letter-spacing: -0.8px; fill: {t['text']}; }}
    .lbl {{ font-family: {FONT_MONO}; font-size: 10px; letter-spacing: 1.4px; fill: {t['dim']}; }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
  </style>
  <rect x="1" y="1" width="898" height="176" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <text class="idx" x="34" y="34">01 / ABOUT</text>
  <rect class="blink" x="120" y="24" width="6" height="12" fill="{t['accent']}"/>

  <text class="title" x="34" y="68">Building clean web apps from interface to backend.</text>
  <text class="body" x="34" y="96">CS student &amp; junior fullstack developer based in Casablanca. I craft responsive</text>
  <text class="body" x="34" y="117">frontends with React &amp; Tailwind, and reliable APIs with PHP/Laravel or Node.js</text>
  <text class="body" x="34" y="138">&amp; Express — backed by SQL &amp; NoSQL databases.</text>

  <!-- Right-side stats divider -->
  <line x1="590" y1="28" x2="590" y2="150" stroke="{t['border']}" stroke-width="1"/>

  <text class="num" x="622" y="88">{public_repos}</text>
  <text class="lbl" x="622" y="108">PUBLIC REPOS</text>

  <text class="num" x="742" y="88">{total_contribs}</text>
  <text class="lbl" x="742" y="108">COMMITS (1Y)</text>

  <line x1="622" y1="126" x2="862" y2="126" stroke="{t['border']}" stroke-width="1"/>
  <text class="lbl" x="622" y="146">FOCUS · FULLSTACK · REST APIS · UI</text>
</svg>
"""


def svg_stack(t, mode):
    rows = [
        ("FRONTEND", ["HTML5", "CSS3", "JavaScript", "React", "Tailwind CSS", "Vite"]),
        ("BACKEND", ["PHP", "Laravel", "Node.js", "Express.js", "REST APIs"]),
        ("DATA & TOOLS", ["MySQL", "PostgreSQL", "MongoDB", "SQLite", "Git", "GitHub", "Figma", "Postman"]),
    ]
    pills_svg = []
    y = 64
    for label, items in rows:
        pills_svg.append(f'<text class="cat" x="34" y="{y + 18}">{escape(label)}</text>')
        x = 165
        for item in items:
            w = max(56, len(item) * 7.6 + 22)
            pills_svg.append(
                f'<rect x="{x}" y="{y}" width="{w:.1f}" height="28" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
                f'<text class="pill" x="{x + w/2:.1f}" y="{y + 18}" text-anchor="middle">{escape(item)}</text>'
            )
            x += w + 8
        y += 40

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="196" viewBox="0 0 900 196" role="img" aria-label="Tech Stack">
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .cat {{ font-family: {FONT_MONO}; font-size: 10.5px; letter-spacing: 1.4px; fill: {t['dim']}; font-weight: 600; }}
    .pill {{ font-family: {FONT_SANS}; font-size: 12px; font-weight: 500; fill: {t['text']}; }}
    .dot {{ animation: glow 2.8s ease-in-out infinite; }}
    @keyframes glow {{ 0%, 100% {{ opacity: 0.9; }} 50% {{ opacity: 0.25; }} }}
  </style>
  <rect x="1" y="1" width="898" height="194" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text class="idx" x="34" y="34">02 / STACK &amp; TOOLING</text>
  <circle class="dot" cx="862" cy="30" r="3.5" fill="{t['accent']}"/>
  {"".join(pills_svg)}
</svg>
"""


def svg_architecture(t, mode):
    nodes = [
        (46, "01", "INTERFACE", "React · Tailwind"),
        (264, "02", "API LAYER", "Express · Laravel"),
        (482, "03", "LOGIC & AUTH", "REST · Middleware"),
        (700, "04", "DATABASE", "SQL · MongoDB"),
    ]
    node_svg = []
    for x, num, title, sub in nodes:
        node_svg.append(
            f'<rect x="{x}" y="58" width="156" height="68" rx="10" fill="{t["pill_bg"]}" stroke="{t["border_strong"]}" stroke-width="1"/>'
            f'<text class="num" x="{x + 16}" y="79">{num}</text>'
            f'<text class="nt" x="{x + 16}" y="99">{escape(title)}</text>'
            f'<text class="ns" x="{x + 16}" y="116">{escape(sub)}</text>'
        )

    connectors = [202, 420, 638]
    conn_svg = []
    for i, cx in enumerate(connectors):
        delay = i * 0.6
        conn_svg.append(
            f'<line x1="{cx}" y1="92" x2="{cx + 62}" y2="92" stroke="{t["border_strong"]}" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<circle cx="{cx}" cy="92" r="3.5" fill="{t["accent"]}">'
            f'<animate attributeName="cx" values="{cx};{cx+62}" dur="1.8s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" dur="1.8s" begin="{delay}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="152" viewBox="0 0 900 152" role="img" aria-label="How I Build">
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .num {{ font-family: {FONT_MONO}; font-size: 10px; fill: {t['dim']}; letter-spacing: 1px; }}
    .nt {{ font-family: {FONT_SANS}; font-size: 12.5px; font-weight: 700; fill: {t['text']}; letter-spacing: 0.4px; }}
    .ns {{ font-family: {FONT_MONO}; font-size: 10.5px; fill: {t['muted']}; }}
  </style>
  <rect x="1" y="1" width="898" height="150" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text class="idx" x="34" y="34">03 / HOW I BUILD</text>
  <text class="idx" x="866" y="34" text-anchor="end">REQUEST FLOW</text>
  {"".join(conn_svg)}
  {"".join(node_svg)}
</svg>
"""


def svg_heatmap(t, mode, contribs):
    total, active_days, peak, longest = compute_stats(contribs)
    # Build 53x7 grid aligned by weekday (Sunday = 0)
    first_dt = datetime.strptime(contribs[0]["date"], "%Y-%m-%d")
    pad = (first_dt.weekday() + 1) % 7  # Sun=0..Sat=6
    cells = [None] * pad + contribs
    cols = math.ceil(len(cells) / 7)
    cell_size = 12
    gap = 3.2
    grid_w = cols * (cell_size + gap) - gap
    start_x = (900 - grid_w) / 2
    start_y = 74

    rects = []
    month_labels = []
    seen_months = set()
    for idx, c in enumerate(cells):
        col = idx // 7
        row = idx % 7
        x = start_x + col * (cell_size + gap)
        y = start_y + row * (cell_size + gap)
        if c is None:
            continue
        lvl = min(4, max(0, c.get("level", 0)))
        fill = t["heat"][lvl]
        rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{fill}"><title>{c["date"]}: {c["count"]}</title></rect>')
        if row == 0:
            ym = c["date"][:7]
            if ym not in seen_months:
                seen_months.add(ym)
                mname = datetime.strptime(c["date"], "%Y-%m-%d").strftime("%b").upper()
                month_labels.append(f'<text class="ml" x="{x:.1f}" y="{start_y - 10}">{mname}</text>')

    legend_x = start_x + grid_w - 118
    legend = [f'<text class="ml" x="{legend_x - 32:.1f}" y="200">LESS</text>']
    for i, col in enumerate(t["heat"]):
        legend.append(f'<rect x="{legend_x + i * 16:.1f}" y="190" width="11" height="11" rx="2" fill="{col}"/>')
    legend.append(f'<text class="ml" x="{legend_x + 86:.1f}" y="200">MORE</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="222" viewBox="0 0 900 222" role="img" aria-label="Contribution Heatmap">
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .summary {{ font-family: {FONT_MONO}; font-size: 11px; fill: {t['muted']}; }}
    .ml {{ font-family: {FONT_MONO}; font-size: 9.5px; letter-spacing: 1px; fill: {t['dim']}; }}
    .hi {{ fill: {t['text']}; font-weight: 700; }}
  </style>
  <rect x="1" y="1" width="898" height="220" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text class="idx" x="34" y="34">04 / CONTRIBUTIONS</text>
  <text class="summary" x="866" y="34" text-anchor="end"><tspan class="hi">{total}</tspan> total · <tspan class="hi">{active_days}</tspan> active days · peak <tspan class="hi">{peak}</tspan> · streak <tspan class="hi">{longest}d</tspan></text>
  {"".join(month_labels)}
  {"".join(rects)}
  <text class="ml" x="{start_x:.1f}" y="200">ROLLING 12 MONTHS · {contribs[0]['date']} → {contribs[-1]['date']}</text>
  {"".join(legend)}
</svg>
"""


def svg_activity(t, mode, contribs):
    # Aggregate by month (last 12 full/partial months)
    monthly = defaultdict(int)
    for c in contribs:
        ym = c["date"][:7]
        monthly[ym] += c["count"]
    keys = sorted(monthly.keys())[-12:]
    vals = [monthly[k] for k in keys]
    labels = [datetime.strptime(k + "-01", "%Y-%m-%d").strftime("%b").upper() for k in keys]

    mx = max(vals) if vals else 1
    mx_ceil = max(10, math.ceil(mx / 20) * 20)

    px_left, px_right = 56, 860
    py_top, py_bot = 68, 198
    w = px_right - px_left
    h = py_bot - py_top
    step = w / max(1, len(vals) - 1)

    pts = []
    for i, v in enumerate(vals):
        x = px_left + i * step
        y = py_bot - (v / mx_ceil) * h
        pts.append((x, y, v, labels[i]))

    # Smooth path via midpoint quadratic Bezier
    d_line = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1][0], pts[i - 1][1]
        x1, y1 = pts[i][0], pts[i][1]
        cx = (x0 + x1) / 2
        d_line += f" C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"
    d_area = f"{d_line} L {pts[-1][0]:.1f} {py_bot:.1f} L {pts[0][0]:.1f} {py_bot:.1f} Z"

    grids = []
    for frac in [0, 0.25, 0.5, 0.75, 1.0]:
        gy = py_bot - frac * h
        gv = int(round(frac * mx_ceil))
        grids.append(
            f'<line x1="{px_left}" y1="{gy:.1f}" x2="{px_right}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-width="1"/>'
            f'<text class="ax" x="{px_left - 10}" y="{gy + 3.5:.1f}" text-anchor="end">{gv}</text>'
        )

    dots = []
    for x, y, v, lbl in pts:
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="2"/>'
            f'<text class="ax" x="{x:.1f}" y="{py_bot + 20}" text-anchor="middle">{lbl}</text>'
        )
        if v == mx or v >= mx * 0.75:
            dots.append(f'<text class="val" x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle">{v}</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="238" viewBox="0 0 900 238" role="img" aria-label="Commit History Graph">
  <defs>
    <linearGradient id="area-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['area_top']}" stop-opacity="{t['area_top_op']}"/>
      <stop offset="100%" stop-color="{t['area_top']}" stop-opacity="{t['area_bot_op']}"/>
    </linearGradient>
  </defs>
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .ax {{ font-family: {FONT_MONO}; font-size: 9.5px; fill: {t['dim']}; letter-spacing: 0.8px; }}
    .val {{ font-family: {FONT_MONO}; font-size: 10px; font-weight: 700; fill: {t['text']}; }}
    .curve {{ stroke-dasharray: 1400; stroke-dashoffset: 1400; animation: drawLine 2.2s ease-out forwards; }}
    @keyframes drawLine {{ to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion:reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x="1" y="1" width="898" height="236" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text class="idx" x="34" y="34">05 / COMMIT HISTORY (12 MONTHS)</text>
  <text class="idx" x="866" y="34" text-anchor="end">PEAK · {mx} / MO</text>
  {"".join(grids)}
  <path d="{d_area}" fill="url(#area-{mode})"/>
  <path class="curve" d="{d_line}" fill="none" stroke="{t['accent']}" stroke-width="2.4" stroke-linecap="round"/>
  {"".join(dots)}
</svg>
"""


def svg_title_work(t, mode):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="58" viewBox="0 0 900 58" role="img" aria-label="Selected Work">
  <style>
    .idx {{ font-family: {FONT_MONO}; font-size: 11px; letter-spacing: 2px; fill: {t['dim']}; }}
    .ttl {{ font-family: {FONT_SANS}; font-size: 20px; font-weight: 700; letter-spacing: -0.4px; fill: {t['text']}; }}
  </style>
  <line x1="1" y1="30" x2="210" y2="30" stroke="{t['border']}" stroke-width="1"/>
  <text class="idx" x="228" y="34">06 / SELECTED WORK</text>
  <line x1="398" y1="30" x2="899" y2="30" stroke="{t['border']}" stroke-width="1"/>
  <rect x="1" y="29" width="44" height="2" fill="{t['accent']}">
    <animate attributeName="x" values="1;855;1" dur="8s" repeatCount="indefinite"/>
  </rect>
</svg>
"""


def project_graphic(kind, t):
    a = t["accent"]
    m = t["dim"]
    if kind == "wave":
        return f"""
        <path d="M 0 38 Q 20 12 40 38 T 80 38 T 120 38" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round">
          <animate attributeName="d" dur="3.4s" repeatCount="indefinite"
            values="M 0 38 Q 20 12 40 38 T 80 38 T 120 38;M 0 38 Q 20 62 40 38 T 80 38 T 120 38;M 0 38 Q 20 12 40 38 T 80 38 T 120 38"/>
        </path>
        <circle cx="60" cy="38" r="3" fill="{a}"/>"""
    if kind == "network":
        return f"""
        <line x1="16" y1="50" x2="60" y2="20" stroke="{m}" stroke-width="1.2"/>
        <line x1="60" y1="20" x2="104" y2="48" stroke="{m}" stroke-width="1.2"/>
        <line x1="16" y1="50" x2="104" y2="48" stroke="{m}" stroke-width="1.2"/>
        <circle cx="16" cy="50" r="5" fill="{a}"><animate attributeName="r" values="4;6;4" dur="2.2s" repeatCount="indefinite"/></circle>
        <circle cx="60" cy="20" r="5" fill="{a}"><animate attributeName="r" values="4;6;4" dur="2.2s" begin="0.7s" repeatCount="indefinite"/></circle>
        <circle cx="104" cy="48" r="5" fill="{a}"><animate attributeName="r" values="4;6;4" dur="2.2s" begin="1.4s" repeatCount="indefinite"/></circle>"""
    if kind == "bars":
        bars = []
        for i, (h1, h2) in enumerate([(22, 48), (44, 20), (30, 54), (50, 28), (26, 44)]):
            bx = 16 + i * 20
            bars.append(
                f'<rect x="{bx}" y="20" width="10" rx="2" fill="{a}" opacity="0.85">'
                f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{2.0 + i*0.25:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="{62-h1};{62-h2};{62-h1}" dur="{2.0 + i*0.25:.2f}s" repeatCount="indefinite"/>'
                f'</rect>'
            )
        return "".join(bars)
    if kind == "radar":
        return f"""
        <circle cx="60" cy="36" r="10" fill="none" stroke="{m}" stroke-width="1.2">
          <animate attributeName="r" values="8;32" dur="2.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.9;0" dur="2.6s" repeatCount="indefinite"/>
        </circle>
        <circle cx="60" cy="36" r="10" fill="none" stroke="{m}" stroke-width="1.2">
          <animate attributeName="r" values="8;32" dur="2.6s" begin="1.3s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.9;0" dur="2.6s" begin="1.3s" repeatCount="indefinite"/>
        </circle>
        <circle cx="60" cy="36" r="5" fill="{a}"/>"""
    if kind == "gears":
        return f"""
        <g transform="translate(46,36)">
          <rect x="-14" y="-14" width="28" height="28" rx="6" fill="none" stroke="{a}" stroke-width="2">
            <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/>
          </rect>
        </g>
        <g transform="translate(80,36)">
          <rect x="-9" y="-9" width="18" height="18" rx="4" fill="none" stroke="{m}" stroke-width="2">
            <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="6s" repeatCount="indefinite"/>
          </rect>
        </g>"""
    return f"""
        <rect x="14" y="18" width="92" height="10" rx="3" fill="{m}" opacity="0.5"/>
        <rect x="14" y="36" width="60" height="8" rx="3" fill="{a}">
          <animate attributeName="width" values="36;84;36" dur="3.4s" repeatCount="indefinite"/>
        </rect>
        <rect x="14" y="50" width="46" height="8" rx="3" fill="{m}" opacity="0.7">
          <animate attributeName="width" values="70;30;70" dur="3.4s" repeatCount="indefinite"/>
        </rect>"""


def svg_project(t, mode, idx, name, tag, line1, line2, kind):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="444" height="184" viewBox="0 0 444 184" role="img" aria-label="{escape(name)}">
  <style>
    .num {{ font-family: {FONT_MONO}; font-size: 10px; letter-spacing: 1.5px; fill: {t['dim']}; }}
    .name {{ font-family: {FONT_SANS}; font-size: 22px; font-weight: 700; letter-spacing: -0.5px; fill: {t['text']}; }}
    .desc {{ font-family: {FONT_SANS}; font-size: 12.5px; fill: {t['muted']}; }}
    .tag {{ font-family: {FONT_MONO}; font-size: 10px; letter-spacing: 1.2px; fill: {t['text']}; }}
    .arr {{ font-family: {FONT_MONO}; font-size: 12px; fill: {t['dim']}; }}
  </style>
  <rect x="3" y="4" width="438" height="176" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text class="num" x="24" y="32">{idx}</text>
  <text class="arr" x="418" y="32" text-anchor="end">↗</text>

  <g transform="translate(296, 46)">
    {project_graphic(kind, t)}
  </g>

  <text class="name" x="24" y="74">{escape(name)}</text>
  <text class="desc" x="24" y="102">{escape(line1)}</text>
  <text class="desc" x="24" y="120">{escape(line2)}</text>

  <rect x="24" y="138" width="{len(tag)*6.8 + 20:.1f}" height="24" rx="5" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <text class="tag" x="34" y="154">{escape(tag)}</text>
</svg>
"""


PROJECTS = [
    ("donify", "01", "DONIFY", "PHP · FULLSTACK", "Web platform built end-to-end with clean", "server-side logic & database design.", "wave"),
    ("linkup", "02", "LINKUP", "LARAVEL · BLADE", "Networking & connection app crafted with", "Laravel MVC and dynamic Blade views.", "network"),
    ("factoryplus", "03", "FACTORYPLUS", "JAVASCRIPT · UI", "Industrial machine & equipment dashboard", "for monitoring factory operations.", "bars"),
    ("geoassist", "04", "GEOASSIST", "JAVASCRIPT · WEB", "Location-focused web assistant designed", "for fast lookup and clean interaction.", "radar"),
    ("toolshare", "05", "TOOLSHARE", "JAVASCRIPT · APP", "Community tool-sharing platform built", "around simple borrowing workflows.", "gears"),
    ("dashboard", "06", "DASHBOARD-GC", "CSS · FRONTEND", "Responsive management dashboard focused", "on layout clarity and sharp typography.", "rows"),
]


def main():
    data = load_contributions()
    contribs = data["contributions"]
    total, _, _, _ = compute_stats(contribs)

    for mode, t in THEMES.items():
        out_dir = os.path.join(ROOT, "cards", mode)
        os.makedirs(out_dir, exist_ok=True)
        files = {
            "switch.svg": svg_switch(t, mode),
            "hero.svg": svg_hero(t, mode),
            "about.svg": svg_about(t, mode, total),
            "stack.svg": svg_stack(t, mode),
            "architecture.svg": svg_architecture(t, mode),
            "heatmap.svg": svg_heatmap(t, mode, contribs),
            "activity.svg": svg_activity(t, mode, contribs),
            "title-work.svg": svg_title_work(t, mode),
        }
        for slug, idx, name, tag, l1, l2, kind in PROJECTS:
            files[f"project-{slug}.svg"] = svg_project(t, mode, idx, name, tag, l1, l2, kind)

        for fname, content in files.items():
            with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as f:
                f.write(content)
        print(f"Wrote {len(files)} SVGs to {out_dir}")


if __name__ == "__main__":
    main()
