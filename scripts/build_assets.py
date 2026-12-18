"""Builds the animated SVG artwork for the profile README ("impact" theme).

    python scripts/build_assets.py

All artwork is drawn here: no external images. Animations use SMIL, which GitHub renders
inside <img> tags. Randomness is seeded, so rebuilding gives identical files.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "assets"
rng = random.Random(7)

BG0, BG1 = "#030007", "#14022a"
PLASMA = "#b026ff"
MAGENTA = "#ff2bd6"
CRIMSON = "#ff2d55"
EMBER = "#ff7a18"
CYAN = "#00f0ff"
TEXT = "#f5ecff"
DIM = "#8b7aa8"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace"

DEFS = f"""
<defs>
  <radialGradient id="space" cx="25%" cy="45%" r="90%">
    <stop offset="0" stop-color="#2a0548"/><stop offset="0.45" stop-color="{BG1}"/>
    <stop offset="1" stop-color="{BG0}"/>
  </radialGradient>
  <radialGradient id="core" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.18" stop-color="#ffd6fb"/>
    <stop offset="0.42" stop-color="{MAGENTA}"/><stop offset="0.72" stop-color="{PLASMA}" stop-opacity="0.55"/>
    <stop offset="1" stop-color="{PLASMA}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="impact" cx="50%" cy="100%" r="60%">
    <stop offset="0" stop-color="{EMBER}" stop-opacity="0.75"/>
    <stop offset="0.35" stop-color="{CRIMSON}" stop-opacity="0.35"/>
    <stop offset="1" stop-color="{CRIMSON}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="vignette" cx="50%" cy="50%" r="75%">
    <stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.75"/>
  </radialGradient>
  <linearGradient id="meteor" x1="1" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{EMBER}" stop-opacity="0"/><stop offset="0.8" stop-color="{EMBER}"/>
    <stop offset="1" stop-color="#fff"/>
  </linearGradient>
  <linearGradient id="beam" x1="0" x2="1">
    <stop offset="0" stop-color="{MAGENTA}" stop-opacity="0"/><stop offset="0.2" stop-color="{MAGENTA}"/>
    <stop offset="0.8" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="bar" x1="0" x2="1">
    <stop offset="0" stop-color="{PLASMA}"/><stop offset="0.6" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="1" fill="#ffffff" opacity="0.035"/>
  </pattern>
  <pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="10" stroke="{PLASMA}" stroke-opacity="0.08" stroke-width="2"/>
  </pattern>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="8"/>
  </filter>
</defs>"""


def svg(width: int, height: int, body: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{DEFS}{body}</svg>\n"
    )


def spin(seconds: float, reverse: bool = False) -> str:
    to = "-360" if reverse else "360"
    return (
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="{to}" '
        f'dur="{seconds}s" repeatCount="indefinite"/>'
    )


def stars(width: int, height: int, count: int) -> str:
    out = []
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        r = rng.choice([0.5, 0.7, 0.9, 1.2, 1.6])
        o = rng.uniform(0.25, 0.9)
        twinkle = ""
        if rng.random() < 0.45:
            twinkle = (
                f'<animate attributeName="opacity" values="{o:.2f};0.1;{o:.2f}" '
                f'dur="{rng.uniform(2, 6):.1f}s" begin="{rng.uniform(0, 5):.1f}s" repeatCount="indefinite"/>'
            )
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}">{twinkle}</circle>')
    return "".join(out)


def meteors(width: int, n: int) -> str:
    """Streaks falling down-left; the bright head leads."""
    out = []
    for i in range(n):
        x = rng.uniform(width * 0.45, width + 300)
        length = rng.uniform(90, 170)
        dur = rng.uniform(2.6, 4.8)
        begin = i * 1.3 + rng.uniform(0, 1)
        tail = f'x1="{x + length * 0.7:.0f}" y1="{-length * 0.7:.0f}" x2="{x:.0f}" y2="0"'
        out.append(
            f'<g opacity="0"><line {tail} stroke="url(#meteor)" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="{x:.0f}" cy="0" r="2.6" fill="#fff" filter="url(#glow)"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 -40" to="-420 460" '
            f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.7;1" '
            f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></g>'
        )
    return "".join(out)


def lightning(cx: float, cy: float, angle_deg: float, length: float, seed: int, begin: float) -> str:
    local = random.Random(seed)
    pts = [(0.0, 0.0)]
    steps = 7
    for i in range(1, steps + 1):
        d = length * i / steps
        jitter = local.uniform(-14, 14) if i < steps else 0
        pts.append((d, jitter))
    a = math.radians(angle_deg)
    coords = " ".join(
        f"{cx + px * math.cos(a) - py * math.sin(a):.1f},{cy + px * math.sin(a) + py * math.cos(a):.1f}"
        for px, py in pts
    )
    return (
        f'<polyline points="{coords}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round" '
        f'filter="url(#glow)" opacity="0"><animate attributeName="opacity" '
        f'values="0;0;1;0.2;1;0;0" keyTimes="0;0.6;0.62;0.64;0.66;0.7;1" dur="3.4s" begin="{begin}s" '
        f'repeatCount="indefinite"/></polyline>'
    )


def energy_core(cx: float, cy: float) -> str:
    waves = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="{MAGENTA}" stroke-width="2" opacity="0">'
        f'<animate attributeName="r" values="40;200" dur="3.6s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0" dur="3.6s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-width" values="4;0.5" dur="3.6s" begin="{b}s" repeatCount="indefinite"/>'
        f"</circle>"
        for b in (0, 1.2, 2.4)
    )
    orbits = []
    for i, (r, dur, color) in enumerate(
        [(108, 6, CYAN), (108, 6, CYAN), (138, 9, MAGENTA), (138, 9, MAGENTA), (165, 14, EMBER), (90, 4, "#fff")]
    ):
        start = math.radians(i * 60)
        sx, sy = cx + r * math.cos(start), cy + r * math.sin(start)
        path = f"M{sx:.1f} {sy:.1f} A{r} {r} 0 1 1 {sx - 0.1:.1f} {sy:.1f}"
        orbits.append(
            f'<circle r="3" fill="{color}" filter="url(#glow)"><animateMotion dur="{dur}s" '
            f'repeatCount="indefinite" path="{path}"/></circle>'
        )
    bolts = "".join(
        lightning(cx, cy, ang, 150 + (i % 2) * 40, seed=i, begin=i * 0.85)
        for i, ang in enumerate([-20, 35, 160, 215])
    )
    return f"""
<g>
  <circle cx="{cx}" cy="{cy}" r="150" fill="{PLASMA}" opacity="0.18" filter="url(#softglow)"/>
  {waves}
  <g transform="translate({cx} {cy})">
    <g><circle r="122" fill="none" stroke="{PLASMA}" stroke-width="1.5" stroke-dasharray="3 9"/>{spin(30, True)}</g>
    <g><circle r="98" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="60 16 8 16"
        filter="url(#glow)"/>{spin(10)}</g>
    <g><path d="M-74 0 A74 74 0 0 1 74 0" fill="none" stroke="{CRIMSON}" stroke-width="3"/>
       <path d="M74 0 A74 74 0 0 1 -74 0" fill="none" stroke="{MAGENTA}" stroke-width="1.5"
         stroke-dasharray="4 6"/>{spin(4, True)}</g>
  </g>
  {bolts}
  <circle cx="{cx}" cy="{cy}" r="64" fill="url(#core)">
    <animate attributeName="r" values="56;70;56" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="20" fill="#fff" filter="url(#glow)">
    <animate attributeName="opacity" values="0.85;1;0.85" dur="0.9s" repeatCount="indefinite"/>
  </circle>
  {"".join(orbits)}
</g>"""


def horizon(width: int, height: int, top: float) -> str:
    vx = width * 0.62
    lines = "".join(
        f'<line x1="{vx:.0f}" y1="{top:.0f}" x2="{vx + i * 110:.0f}" y2="{height}"/>' for i in range(-14, 15)
    )
    rows = "".join(
        f'<line x1="0" x2="{width}" y1="{top}" y2="{top}">'
        f'<animate attributeName="y1" values="{top};{height}" dur="3s" begin="{-i * 0.5}s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines="0.5 0 1 1" keyTimes="0;1"/>'
        f'<animate attributeName="y2" values="{top};{height}" dur="3s" begin="{-i * 0.5}s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines="0.5 0 1 1" keyTimes="0;1"/></line>'
        for i in range(6)
    )
    return f"""
<ellipse cx="{vx}" cy="{height + 40}" rx="{width * 0.75}" ry="{height - top + 120}" fill="url(#impact)">
  <animate attributeName="opacity" values="0.75;1;0.75" dur="4s" repeatCount="indefinite"/>
</ellipse>
<g stroke="{CRIMSON}" stroke-opacity="0.28" stroke-width="1">{lines}{rows}</g>
<line x1="0" y1="{top}" x2="{width}" y2="{top}" stroke="{EMBER}" stroke-width="1.5" opacity="0.8" filter="url(#glow)"/>"""


def glitch_text(x: float, y: float, text: str, size: int, spacing: int = 7, anchor: str = "start") -> str:
    t = escape(text)
    base = (
        f'font-family="{MONO}" font-size="{size}" font-weight="800" letter-spacing="{spacing}" '
        f'text-anchor="{anchor}"'
    )
    jitter_c = "0 0;0 0;-5 0;3 -1;0 0;0 0;-2 1;0 0"
    jitter_m = "0 0;0 0;5 0;-3 1;0 0;0 0;3 -1;0 0"
    keys = "0;0.55;0.57;0.59;0.61;0.86;0.88;1"
    return f"""
<g>
  <text x="{x}" y="{y}" {base} fill="{CYAN}" opacity="0.85">{t}
    <animateTransform attributeName="transform" type="translate" values="{jitter_c}" keyTimes="{keys}"
      dur="4s" calcMode="discrete" repeatCount="indefinite"/></text>
  <text x="{x}" y="{y}" {base} fill="{MAGENTA}" opacity="0.85">{t}
    <animateTransform attributeName="transform" type="translate" values="{jitter_m}" keyTimes="{keys}"
      dur="4s" calcMode="discrete" repeatCount="indefinite"/></text>
  <text x="{x}" y="{y}" {base} fill="{TEXT}" filter="url(#glow)">{t}
    <animate attributeName="opacity" values="1;1;0.6;1;1" keyTimes="0;0.56;0.58;0.6;1" dur="4s"
      repeatCount="indefinite"/></text>
</g>"""


def frame(w: float, h: float, color: str = MAGENTA, inset: float = 14, size: float = 30) -> str:
    x, y, ww, hh, s = inset, inset, w - 2 * inset, h - 2 * inset, size
    paths = [
        f"M{x} {y + s}V{y}H{x + s}",
        f"M{x + ww - s} {y}H{x + ww}V{y + s}",
        f"M{x + ww} {y + hh - s}V{y + hh}H{x + ww - s}",
        f"M{x + s} {y + hh}H{x}V{y + hh - s}",
    ]
    return "".join(
        f'<path d="{p}" fill="none" stroke="{color}" stroke-width="2.5" filter="url(#glow)"/>' for p in paths
    )


def header() -> str:
    w, h = 1200, 420
    bars = []
    for i, (label, color) in enumerate([("GCP DATA CORE", CYAN), ("RAG ENGINE", MAGENTA), ("SCRAPER SWARM", EMBER)]):
        y = 224 + i * 26
        begin = 0.5 + i * 0.6
        bars.append(f"""
<text x="432" y="{y + 11}" font-family="{MONO}" font-size="13" fill="{DIM}" letter-spacing="2">{label}</text>
<rect x="600" y="{y}" width="360" height="12" fill="#ffffff" fill-opacity="0.06" stroke="{color}" stroke-opacity="0.35"/>
<rect x="600" y="{y}" width="0" height="12" fill="url(#bar)" filter="url(#glow)">
  <animate attributeName="width" values="0;360" dur="1.4s" begin="{begin}s" fill="freeze"
    calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/>
</rect>
<text x="975" y="{y + 11}" font-family="{MONO}" font-size="13" fill="{color}" opacity="0">ONLINE
  <animate attributeName="opacity" from="0" to="1" begin="{begin + 1.4}s" dur="0.2s" fill="freeze"/></text>""")
    body = f"""
<rect width="{w}" height="{h}" fill="url(#space)"/>
{stars(w, h - 90, 150)}
{meteors(w, 6)}
{horizon(w, h, h - 92)}
{energy_core(205, 200)}
{glitch_text(428, 140, "VISHUL CHAUHAN", 60)}
<text x="432" y="184" font-family="{MONO}" font-size="19" fill="{CYAN}" letter-spacing="3">
  DATA &amp; AI ENGINEER  //  GCP · AIRFLOW · BIGQUERY · RAG</text>
<line x1="432" y1="204" x2="1010" y2="204" stroke="url(#beam)" stroke-width="1.5"/>
{"".join(bars)}
<text x="432" y="{h - 106}" font-family="{MONO}" font-size="14" font-weight="700" fill="{EMBER}"
  letter-spacing="3" opacity="0">▲ STATUS: ONLINE · OPEN FOR FREELANCE MISSIONS
  <animate attributeName="opacity" values="0;1;1;0.35;1" keyTimes="0;0.05;0.7;0.85;1" dur="2.4s" begin="2.4s"
    repeatCount="indefinite"/></text>
<g font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="2">
  <text x="{w - 44}" y="50" text-anchor="end">SECTOR KARL-VC · IST +05:30</text>
  <text x="{w - 44}" y="70" text-anchor="end" fill="{CRIMSON}">● LIVE
    <animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/></text>
</g>
<rect width="{w}" height="{h}" fill="url(#scanlines)"/>
<rect width="{w}" height="{h}" fill="url(#vignette)"/>
<rect x="0" y="-60" width="{w}" height="60" fill="{CYAN}" opacity="0.05">
  <animate attributeName="y" values="-60;{h}" dur="5s" repeatCount="indefinite"/>
</rect>
{frame(w, h)}
"""
    return svg(w, h, body, "Vishul Chauhan - Data & AI Engineer")


def override() -> str:
    w = 1200
    lines = [
        ("$", "sudo ./override --profile vishul", TEXT, ""),
        (">", "igniting data_core", CYAN, "[ OK ]"),
        (">", "loading gcp_modules: bigquery · composer · dataflow · dlp", CYAN, "[ OK ]"),
        (">", "pii_shield: dlp + column masking + iam", MAGENTA, "[ ARMED ]"),
        (">", "rag_engine: citations=ON · guessing=BLOCKED", CYAN, "[ OK ]"),
        (">", "scraper_swarm: robots.txt=RESPECTED · backoff=ADAPTIVE", CYAN, "[ OK ]"),
        (">", "field record: SMBC-backed US digital bank · claims bots x 6-8 payers", TEXT, "[ VERIFIED ]"),
        ("»", "all systems at full power. awaiting your next mission_", EMBER, ""),
    ]
    top = 74
    h = top + len(lines) * 32 + 26
    rows = []
    for i, (prompt, text, color, tag) in enumerate(lines):
        y = top + 22 + i * 32
        begin = 0.6 + i * 0.5
        tag_svg = (
            f'<text x="{w - 34}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="15" '
            f'fill="{MAGENTA if "ARMED" in tag else CYAN}" filter="url(#glow)">{escape(tag)}</text>'
            if tag
            else ""
        )
        rows.append(
            f'<g opacity="0"><text x="34" y="{y}" font-family="{MONO}" font-size="17" fill="{PLASMA}">'
            f'{escape(prompt)}</text><text x="62" y="{y}" font-family="{MONO}" font-size="17" fill="{color}">'
            f"{escape(text)}</text>{tag_svg}"
            f'<animate attributeName="opacity" values="0;1;0.3;1" keyTimes="0;0.3;0.6;1" begin="{begin}s" '
            f'dur="0.25s" fill="freeze"/></g>'
        )
    perim = 2 * (w + h)
    body = f"""
<rect width="{w}" height="{h}" rx="12" fill="{BG0}"/>
<rect width="{w}" height="{h}" rx="12" fill="url(#hatch)"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="none" stroke="{PLASMA}" stroke-opacity="0.6"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="none" stroke="{MAGENTA}" stroke-width="2.5"
  stroke-dasharray="160 {perim}" filter="url(#glow)">
  <animate attributeName="stroke-dashoffset" values="0;-{perim + 160}" dur="6s" repeatCount="indefinite"/>
</rect>
<path d="M13 1H{w - 13}A12 12 0 0 1 {w - 1} 13V45H1V13A12 12 0 0 1 13 1Z" fill="{CRIMSON}" opacity="0.16"/>
<text x="30" y="30" font-family="{MONO}" font-size="15" font-weight="700" fill="{CRIMSON}" letter-spacing="4">
  ⚠ SYSTEM OVERRIDE<animate attributeName="opacity" values="1;0.25;1" dur="1s" repeatCount="indefinite"/></text>
<text x="{w - 30}" y="30" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="2">
  root@vishul : ~/core</text>
{"".join(rows)}
<rect width="{w}" height="{h}" rx="12" fill="url(#scanlines)"/>
<rect width="{w}" height="{h}" rx="12" fill="{MAGENTA}" opacity="0">
  <animate attributeName="opacity" values="0;0;0.12;0;0.08;0" keyTimes="0;0.8;0.81;0.83;0.84;1" dur="5s"
    begin="5s" repeatCount="indefinite"/></rect>
"""
    return svg(w, h, body, "System override boot sequence")


def divider() -> str:
    w, h = 1200, 40
    path = f"M0 20H480l14-12h212l14 12H{w}"
    sparks = "".join(
        f'<circle cx="{600 + dx}" cy="{8 + dy}" r="1.6" fill="{EMBER}" opacity="0"><animate attributeName="opacity" '
        f'values="0;1;0" dur="1.2s" begin="{i * 0.3}s" repeatCount="indefinite"/><animate attributeName="cy" '
        f'values="{8 + dy};{-6 + dy}" dur="1.2s" begin="{i * 0.3}s" repeatCount="indefinite"/></circle>'
        for i, (dx, dy) in enumerate([(-60, 0), (-20, 2), (25, 1), (70, 0)])
    )
    body = f"""
<path d="{path}" fill="none" stroke="url(#beam)" stroke-width="1.6" opacity="0.7"/>
<g filter="url(#glow)">
  <circle r="5" fill="#fff"><animateMotion dur="3s" repeatCount="indefinite" path="{path}"/></circle>
  <circle r="9" fill="{MAGENTA}" opacity="0.5"><animateMotion dur="3s" begin="0.06s" repeatCount="indefinite"
    path="{path}"/></circle>
</g>
<rect x="592" y="2" width="16" height="16" fill="none" stroke="{CYAN}" stroke-width="2"
  transform="rotate(45 600 10)" filter="url(#glow)">
  <animate attributeName="stroke" values="{CYAN};{MAGENTA};{CYAN}" dur="2s" repeatCount="indefinite"/></rect>
{sparks}
"""
    return svg(w, h, body, "divider")


def card(index: int, name: str, lines: list[str], stack: str, color: str) -> str:
    w, h = 580, 230
    cut = 26
    frame_d = f"M{cut} 1H{w - 1}V{h - cut}L{w - cut} {h - 1}H1V{cut}Z"
    perimeter = 2 * (w + h)
    body_lines = "".join(
        f'<text x="32" y="{106 + i * 24}" font-family="{MONO}" font-size="15" fill="{TEXT}">{escape(t)}</text>'
        for i, t in enumerate(lines)
    )
    body = f"""
<path d="{frame_d}" fill="{BG0}"/>
<path d="{frame_d}" fill="url(#hatch)"/>
<circle cx="{w - 70}" cy="60" r="90" fill="{color}" opacity="0.12" filter="url(#softglow)"/>
<path d="{frame_d}" fill="none" stroke="{PLASMA}" stroke-opacity="0.55" stroke-width="1.5"/>
<path d="{frame_d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="110 {perimeter}"
  filter="url(#glow)"><animate attributeName="stroke-dashoffset" values="0;-{perimeter + 110}"
  dur="{4 + index * 0.6:.1f}s" repeatCount="indefinite"/></path>
<text x="32" y="40" font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="3">MODULE {index:02d} // ACTIVE</text>
<circle cx="{w - 34}" cy="36" r="5" fill="{color}" filter="url(#glow)">
  <animate attributeName="r" values="4;7;4" dur="1.4s" repeatCount="indefinite"/></circle>
<text x="32" y="74" font-family="{MONO}" font-size="21" font-weight="800" fill="{color}"
  filter="url(#glow)">{escape(name)}</text>
{body_lines}
<rect x="32" y="{h - 58}" width="{w - 64}" height="3" fill="#ffffff" fill-opacity="0.06"/>
<rect x="32" y="{h - 58}" width="0" height="3" fill="url(#bar)">
  <animate attributeName="width" values="0;{w - 64};{w - 64}" keyTimes="0;0.6;1" dur="3s" repeatCount="indefinite"/></rect>
<text x="32" y="{h - 26}" font-family="{MONO}" font-size="13" fill="{DIM}">STACK ▸ <tspan fill="{TEXT}">{escape(stack)}</tspan></text>
<rect width="{w}" height="{h}" fill="url(#scanlines)"/>
"""
    return svg(w, h, body, name)


ARSENAL = [
    ("Python", CYAN), ("SQL", CYAN), ("BigQuery", CYAN), ("Airflow", CYAN), ("PySpark", CYAN),
    ("Pub/Sub", CYAN), ("Dataflow", PLASMA), ("Cloud Composer", PLASMA),
    ("Cloud DLP", PLASMA), ("GCS", PLASMA), ("AWS Lambda", PLASMA), ("SQS", PLASMA),
    ("Docker", PLASMA), ("Terraform", PLASMA), ("OpenAI API", MAGENTA), ("RAG", MAGENTA),
    ("pgvector", MAGENTA), ("n8n", MAGENTA), ("FastAPI", EMBER), ("Django", EMBER),
    ("PostgreSQL", EMBER), ("Selenium RPA", EMBER), ("asyncio", EMBER), ("GitHub Actions", EMBER),
]


def arsenal() -> str:
    per_row, r = 8, 60
    hw = math.sqrt(3) * r  # pointy-top hexagon width
    rows = math.ceil(len(ARSENAL) / per_row)
    w = 1200
    left = (w - (per_row * hw + hw / 2)) / 2 + hw / 2
    h = int(40 + r + (rows - 1) * r * 1.5 + r + 60)
    hexes = []
    for i, (label, color) in enumerate(ARSENAL):
        row, col = divmod(i, per_row)
        cx = left + col * hw + (hw / 2 if row % 2 else 0)
        cy = 40 + r + row * r * 1.5
        pts = " ".join(
            f"{cx + (r - 4) * math.cos(math.radians(60 * k - 30)):.1f},"
            f"{cy + (r - 4) * math.sin(math.radians(60 * k - 30)):.1f}"
            for k in range(6)
        )
        begin = cx / w * 2.4  # left-to-right pulse wave
        words = label.split(" ")
        if len(label) > 9 and len(words) > 1:
            text = (
                f'<text x="{cx:.1f}" y="{cy - 2:.1f}" text-anchor="middle">{escape(words[0])}</text>'
                f'<text x="{cx:.1f}" y="{cy + 15:.1f}" text-anchor="middle">{escape(" ".join(words[1:]))}</text>'
            )
        else:
            text = f'<text x="{cx:.1f}" y="{cy + 5:.1f}" text-anchor="middle">{escape(label)}</text>'
        hexes.append(
            f'<g><polygon points="{pts}" fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-opacity="0.55" '
            f'stroke-width="1.5"><animate attributeName="fill-opacity" values="0.06;0.32;0.06" dur="3.2s" '
            f'begin="{begin:.2f}s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" '
            f'values="0.55;1;0.55" dur="3.2s" begin="{begin:.2f}s" repeatCount="indefinite"/></polygon>'
            f'<g font-family="{MONO}" font-size="13" font-weight="700" fill="{TEXT}">{text}</g></g>'
        )
    legend = "".join(
        f'<rect x="{x}" y="{h - 30}" width="10" height="10" fill="{c}"/><text x="{x + 16}" y="{h - 21}" '
        f'font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="2">{t}</text>'
        for x, c, t in [
            (320, CYAN, "DATA CORE"), (470, PLASMA, "CLOUD"), (580, MAGENTA, "AI"),
            (660, EMBER, "AUTOMATION &amp; BACKEND"),
        ]
    )
    body = f"""
<rect width="{w}" height="{h}" rx="12" fill="{BG0}"/>
<rect width="{w}" height="{h}" rx="12" fill="url(#hatch)"/>
{"".join(hexes)}
{legend}
<rect width="{w}" height="{h}" rx="12" fill="url(#scanlines)"/>
"""
    return svg(w, h, body, "Tech arsenal")


def footer() -> str:
    w, h = 1200, 160
    shock = "".join(
        f'<ellipse cx="600" cy="80" rx="10" ry="3" fill="none" stroke="{MAGENTA}" opacity="0">'
        f'<animate attributeName="rx" values="10;640" dur="3s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="ry" values="3;44" dur="3s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0" dur="3s" begin="{b}s" repeatCount="indefinite"/></ellipse>'
        for b in (0, 1.5)
    )
    body = f"""
<rect width="{w}" height="{h}" fill="url(#space)"/>
{stars(w, 80, 60)}
{horizon(w, h, 80)}
{shock}
{glitch_text(600, 62, "// SIGNAL END //", 28, spacing=6, anchor="middle")}
<text x="600" y="{h - 24}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{TEXT}" letter-spacing="3">
  OPEN A CHANNEL ON UPWORK · CHATCV.DUCKDNS.ORG</text>
<rect width="{w}" height="{h}" fill="url(#scanlines)"/>
<rect width="{w}" height="{h}" fill="url(#vignette)"/>
"""
    return svg(w, h, body, "Signal end")


CARDS = [
    (
        "airflow-bigquery-feed-pipeline",
        ["New feed = one config line, not a new DAG.", "Schema-drift checks, late-feed alerts,",
         "idempotent partition loads, row audits."],
        "Airflow · BigQuery · GCS · Python", CYAN,
    ),
    (
        "bigquery-pii-masking",
        ["Same query, three results by role:", "real values, masked values, or denied.",
         "Cloud DLP scrubs PII from free text."],
        "BigQuery · DLP · Terraform", MAGENTA,
    ),
    (
        "polite-async-scraper",
        ["robots.txt + per-site rate limits,", "Retry-After backoff, resume after crash,",
         "alerts when a site changes its layout."],
        "asyncio · httpx · SQLite", EMBER,
    ),
    (
        "rag-docs-assistant",
        ["Answers with citations, or says", "\"not found\" instead of guessing.",
         "100% top-3 retrieval on its own eval."],
        "FastAPI · pgvector · OpenAI", PLASMA,
    ),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    files = {
        "header.svg": header(),
        "override.svg": override(),
        "divider.svg": divider(),
        "arsenal.svg": arsenal(),
        "footer.svg": footer(),
    }
    for i, (name, lines, stack, color) in enumerate(CARDS, 1):
        files[f"card-{name}.svg"] = card(i, name, lines, stack, color)
    for name, content in files.items():
        (OUT / name).write_text(content)
    print({n: f"{len(c) // 1024} KB" for n, c in files.items()})


if __name__ == "__main__":
    main()
