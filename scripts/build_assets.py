"""Builds the animated HUD-style SVGs used by the profile README.

    python scripts/build_assets.py

Everything is drawn here (no external images), so the theme can be tweaked in one place.
Animations use SMIL, which GitHub renders inside <img> tags.
"""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "assets"

CYAN = "#00e5ff"
CYAN_SOFT = "#5cf2ff"
MINT = "#3dffc5"
BG0, BG1 = "#04080f", "#0a1a2c"
GRID = "#0d2637"
TEXT = "#d7f6ff"
DIM = "#6f93a6"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'DejaVu Sans Mono',monospace"

DEFS = f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/>
  </linearGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="{GRID}" stroke-width="1"/>
  </pattern>
  <linearGradient id="scan" x1="0" x2="0" y1="0" y2="1">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
    <stop offset="1" stop-color="{CYAN}" stop-opacity="0.28"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="2.6" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>"""


def svg(width: int, height: int, body: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{DEFS}{body}</svg>\n"
    )


def corners(x: float, y: float, w: float, h: float, size: float = 18, color: str = CYAN) -> str:
    """HUD-style corner brackets around a rectangle."""
    s = size
    paths = [
        f"M{x} {y + s}V{y}H{x + s}",
        f"M{x + w - s} {y}H{x + w}V{y + s}",
        f"M{x + w} {y + h - s}V{y + h}H{x + w - s}",
        f"M{x + s} {y + h}H{x}V{y + h - s}",
    ]
    return "".join(f'<path d="{p}" fill="none" stroke="{color}" stroke-width="2"/>' for p in paths)


def spin(seconds: float, reverse: bool = False) -> str:
    to = "-360" if reverse else "360"
    return (
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="{to}" '
        f'dur="{seconds}s" repeatCount="indefinite"/>'
    )


def ticks(radius: float, count: int, long_every: int = 5) -> str:
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        inner = radius - (10 if i % long_every == 0 else 5)
        x1, y1 = inner * math.cos(a), inner * math.sin(a)
        x2, y2 = radius * math.cos(a), radius * math.sin(a)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    return "".join(out)


def hexagon(r: float) -> str:
    pts = " ".join(
        f"{r * math.cos(math.radians(60 * i - 90)):.1f},{r * math.sin(math.radians(60 * i - 90)):.1f}"
        for i in range(6)
    )
    return pts


def scanner(cx: float, cy: float, scale: float = 1.0) -> str:
    """An original rotating scanner emblem: segmented rings, tick ring, hex core."""
    return f"""
<g transform="translate({cx} {cy}) scale({scale})">
  <circle r="118" fill="none" stroke="{CYAN}" stroke-opacity="0.18" stroke-width="1"/>
  <g stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1.4">{ticks(112, 72, 6)}{spin(60, True)}</g>
  <g><circle r="96" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="46 12 6 12"
      filter="url(#glow)"/>{spin(14)}</g>
  <g><circle r="80" fill="none" stroke="{CYAN_SOFT}" stroke-width="2" stroke-dasharray="2 7"/>{spin(9, True)}</g>
  <g><path d="M0 -66 A66 66 0 0 1 57 33" fill="none" stroke="{MINT}" stroke-width="2.5"/>
     <path d="M0 66 A66 66 0 0 1 -57 -33" fill="none" stroke="{MINT}" stroke-width="2.5"/>{spin(5)}</g>
  <polygon points="{hexagon(44)}" fill="{CYAN}" fill-opacity="0.08" stroke="{CYAN}" stroke-width="2"
    filter="url(#glow)">
    <animate attributeName="fill-opacity" values="0.05;0.22;0.05" dur="2.4s" repeatCount="indefinite"/>
  </polygon>
  <text y="9" text-anchor="middle" font-family="{MONO}" font-size="26" font-weight="700"
    fill="{TEXT}" filter="url(#glow)" letter-spacing="2">VC</text>
</g>"""


def header() -> str:
    w, h = 1200, 320
    status = [
        ("SYSTEMS", "ONLINE", MINT),
        ("DATA PIPELINES", "NOMINAL", MINT),
        ("RAG ENGINE", "GROUNDED · CITED", CYAN),
        ("STATUS", "OPEN FOR FREELANCE MISSIONS", CYAN),
    ]
    rows = []
    for i, (label, value, color) in enumerate(status):
        y = 198 + i * 26
        dots = "." * (18 - len(label))
        cursor = ""
        if i == len(status) - 1:
            cursor = (
                f'<tspan fill="{CYAN}"> _<animate attributeName="opacity" values="1;0;1" dur="1s" '
                f'repeatCount="indefinite"/></tspan>'
            )
        rows.append(
            f'<text x="346" y="{y}" font-family="{MONO}" font-size="15" fill="{DIM}" opacity="0">'
            f'{escape(label)} {dots} <tspan fill="{color}">{escape(value)}</tspan>{cursor}'
            f'<animate attributeName="opacity" from="0" to="1" begin="{0.6 + i * 0.45}s" dur="0.2s" '
            f'fill="freeze"/></text>'
        )
    body = f"""
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" fill="url(#grid)"/>
<rect x="0" y="-80" width="{w}" height="80" fill="url(#scan)">
  <animate attributeName="y" values="-80;{h};-80" dur="7s" repeatCount="indefinite"/>
</rect>
{corners(14, 14, w - 28, h - 28, 26)}
{scanner(180, 160)}
<line x1="320" y1="62" x2="320" y2="262" stroke="{CYAN}" stroke-opacity="0.35"/>
<text x="344" y="112" font-family="{MONO}" font-size="54" font-weight="800" fill="{TEXT}"
  letter-spacing="6" filter="url(#glow)">VISHUL CHAUHAN</text>
<text x="347" y="150" font-family="{MONO}" font-size="19" fill="{CYAN}" letter-spacing="2">
  DATA &amp; AI ENGINEER // GCP · AIRFLOW · BIGQUERY · RAG</text>
{"".join(rows)}
<text x="{w - 40}" y="46" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">
  SYS.ID KARL-VC · IST +05:30</text>
<text x="{w - 40}" y="{h - 32}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">
  v2026.12 · ALL MODULES LOADED</text>
"""
    return svg(w, h, body, "Vishul Chauhan - Data & AI Engineer")


def boot() -> str:
    w = 1200
    lines = [
        ("$", "boot --profile vishul", TEXT),
        (">", "initialising data_core .................... OK", MINT),
        (">", "loading gcp_modules [bigquery, composer, dataflow, dlp] .. OK", MINT),
        (">", "pii_shield: dlp + column masking + iam .... ARMED", CYAN),
        (">", "rag_engine: citations=ON  guessing=BLOCKED  OK", MINT),
        (">", "scrapers: robots.txt=RESPECTED  backoff=ADAPTIVE", CYAN),
        (">", "track record: SMBC-backed US digital bank · claims bots x 6-8 payers", TEXT),
        ("»", "ready. awaiting your next mission_", MINT),
    ]
    h = 70 + len(lines) * 30
    rows = []
    for i, (prompt, text, color) in enumerate(lines):
        y = 58 + i * 30
        begin = 0.3 + i * 0.55
        rows.append(
            f'<g opacity="0"><text x="40" y="{y}" font-family="{MONO}" font-size="17" fill="{CYAN}">'
            f'{escape(prompt)}</text><text x="66" y="{y}" font-family="{MONO}" font-size="17" '
            f'fill="{color}">{escape(text)}</text>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="0.15s" '
            f'fill="freeze"/></g>'
        )
    body = f"""
<rect width="{w}" height="{h}" rx="10" fill="{BG0}"/>
<rect width="{w}" height="{h}" rx="10" fill="url(#grid)" opacity="0.6"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{CYAN}"
  stroke-opacity="0.35"/>
<circle cx="24" cy="20" r="5" fill="#ff5f57"/><circle cx="42" cy="20" r="5" fill="#febc2e"/>
<circle cx="60" cy="20" r="5" fill="#28c840"/>
<text x="{w / 2}" y="24" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{DIM}">
  vishul@hud: ~/systems</text>
{"".join(rows)}
"""
    return svg(w, h, body, "Boot sequence")


def divider() -> str:
    w, h = 1200, 34
    body = f"""
<path d="M0 17H470l12-10h236l12 10H{w}" fill="none" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="1.5"/>
<circle r="4" fill="{CYAN}" filter="url(#glow)">
  <animateMotion dur="4s" repeatCount="indefinite" path="M0 17H470l12-10h236l12 10H{w}"/>
</circle>
<g fill="{CYAN}" opacity="0.8"><rect x="596" y="3" width="8" height="8" transform="rotate(45 600 7)"/></g>
"""
    return svg(w, h, body, "divider")


def card(index: int, name: str, lines: list[str], stack: str) -> str:
    w, h = 580, 210
    cut = 22
    frame = f"M{cut} 1H{w - 1}V{h - cut}L{w - cut} {h - 1}H1V{cut}Z"
    body_lines = "".join(
        f'<text x="30" y="{98 + i * 24}" font-family="{MONO}" font-size="15" fill="{TEXT}">{escape(t)}</text>'
        for i, t in enumerate(lines)
    )
    body = f"""
<path d="{frame}" fill="{BG0}"/>
<path d="{frame}" fill="url(#grid)" opacity="0.7"/>
<path d="{frame}" fill="none" stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1.5"/>
<text x="30" y="36" font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="2">
  MODULE {index:02d}</text>
<g transform="translate({w - 36} 30)">
  <circle r="5" fill="{MINT}"><animate attributeName="opacity" values="1;0.25;1" dur="1.6s"
    repeatCount="indefinite"/></circle>
</g>
<text x="{w - 50}" y="35" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MINT}">ONLINE</text>
<text x="30" y="66" font-family="{MONO}" font-size="21" font-weight="700" fill="{CYAN}"
  filter="url(#glow)">{escape(name)}</text>
{body_lines}
<line x1="30" y1="{h - 46}" x2="{w - 30}" y2="{h - 46}" stroke="{CYAN}" stroke-opacity="0.2"/>
<text x="30" y="{h - 22}" font-family="{MONO}" font-size="13" fill="{DIM}">STACK › <tspan fill="{TEXT}">
  {escape(stack)}</tspan></text>
"""
    return svg(w, h, body, name)


def footer() -> str:
    w, h = 1200, 90
    body = f"""
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" fill="url(#grid)"/>
{corners(10, 10, w - 20, h - 20, 16)}
<text x="{w / 2}" y="52" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{CYAN}"
  letter-spacing="4">// END OF TRANSMISSION · THANKS FOR VISITING //
  <animate attributeName="opacity" values="1;0.45;1" dur="3s" repeatCount="indefinite"/></text>
"""
    return svg(w, h, body, "End of transmission")


CARDS = [
    (
        "airflow-bigquery-feed-pipeline",
        ["New feed = one config line, not a new DAG.", "Schema-drift checks, late-feed alerts,", "idempotent partition loads, row audits."],
        "Airflow · BigQuery · GCS · Python",
    ),
    (
        "bigquery-pii-masking",
        ["Same query, three results by role:", "real values, masked values, or denied.", "Cloud DLP scrubs PII from free text."],
        "BigQuery · DLP · Terraform",
    ),
    (
        "polite-async-scraper",
        ["robots.txt + per-site rate limits,", "Retry-After backoff, resume after crash,", "alerts when a site changes its layout."],
        "asyncio · httpx · SQLite",
    ),
    (
        "rag-docs-assistant",
        ["Answers with citations, or says", "\"not found\" instead of guessing.", "100% top-3 retrieval on its own eval."],
        "FastAPI · pgvector · OpenAI",
    ),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "header.svg").write_text(header())
    (OUT / "boot.svg").write_text(boot())
    (OUT / "divider.svg").write_text(divider())
    (OUT / "footer.svg").write_text(footer())
    for i, (name, lines, stack) in enumerate(CARDS, 1):
        (OUT / f"card-{name}.svg").write_text(card(i, name, lines, stack))
    print("built", sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
