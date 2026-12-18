"""Static LinkedIn artwork in the same "impact" theme as the GitHub profile.

    python scripts/build_linkedin.py      # writes PNGs to linkedin/

LinkedIn only shows still images, so animated elements are frozen at a good-looking frame.
"""

from __future__ import annotations

import re
from pathlib import Path

import cairosvg

import build_assets as A

OUT = Path(__file__).resolve().parents[1] / "linkedin"
MONO = "'DejaVu Sans Mono',monospace"


def freeze(svg_text: str) -> str:
    """Drop SMIL animation and show everything that would animate into view."""
    s = re.sub(r"<animate[^>]*/>", "", svg_text)
    s = re.sub(r"<animateTransform[^>]*/>", "", s)
    s = re.sub(r"<animateMotion[^>]*/>", "", s)
    s = s.replace('opacity="0">', 'opacity="1">')
    s = s.replace(A.MONO, MONO)
    # static RGB split for the glitch title
    s = s.replace(f'fill="{A.CYAN}" opacity="0.85">', f'fill="{A.CYAN}" opacity="0.85" transform="translate(-4 0)">')
    s = s.replace(f'fill="{A.MAGENTA}" opacity="0.85">', f'fill="{A.MAGENTA}" opacity="0.85" transform="translate(4 0)">')
    # the PNG renderer can't blur, so drop soft-glow blobs instead of showing flat discs
    s = re.sub(r'<circle[^>]*filter="url\(#softglow\)"/>', "", s)
    return s


def static_meteors(points: list[tuple[int, int, int]]) -> str:
    out = []
    for x, y, length in points:
        out.append(
            f'<line x1="{x + length * 0.7:.0f}" y1="{y - length * 0.7:.0f}" x2="{x}" y2="{y}" '
            f'stroke="url(#meteor)" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y}" r="2.8" fill="#fff" filter="url(#glow)"/>'
        )
    return "".join(out)


def chip(x: float, y: float, text: str, color: str) -> str:
    width = len(text) * 10.7 + 34
    return (
        f'<rect x="{x}" y="{y}" width="{width:.0f}" height="38" rx="4" fill="{color}" fill-opacity="0.12" '
        f'stroke="{color}" stroke-width="1.5"/>'
        f'<text x="{x + 17}" y="{y + 25}" font-family="{MONO}" font-size="16" font-weight="700" fill="{color}" '
        f'letter-spacing="1">{text}</text>'
    ), width


def banner() -> str:
    w, h = 1584, 396
    # LinkedIn puts the profile photo over the bottom-left, so the story lives in the right two-thirds.
    chip1, w1 = chip(490, 282, "OPEN FOR FREELANCE · UPWORK", A.EMBER)
    chip2, _ = chip(490 + w1 + 16, 282, "LIVE RAG DEMO · CHATCV.DUCKDNS.ORG", A.CYAN)
    body = f"""
<rect width="{w}" height="{h}" fill="url(#space)"/>
{A.stars(w, h - 80, 190)}
{static_meteors([(420, 120, 150), (980, 60, 120), (1180, 240, 170), (300, 300, 110), (760, 30, 90)])}
{A.horizon(w, h, h - 70)}
{A.energy_core(1405, 178)}
{A.glitch_text(490, 130, "VISHUL CHAUHAN", 58, spacing=6)}
<text x="494" y="178" font-family="{MONO}" font-size="24" fill="{A.CYAN}" letter-spacing="4">DATA &amp; AI ENGINEER</text>
<text x="494" y="218" font-family="{MONO}" font-size="18" fill="{A.TEXT}" letter-spacing="2">
  GCP · BigQuery · Airflow · Dataflow · DLP · RAG · Python</text>
<line x1="494" y1="244" x2="1180" y2="244" stroke="url(#beam)" stroke-width="2"/>
{chip1}{chip2}
<rect width="{w}" height="{h}" fill="url(#scanlines)"/>
<rect width="{w}" height="{h}" fill="url(#vignette)"/>
{A.frame(w, h, inset=12, size=34)}
"""
    return A.svg(w, h, body, "Vishul Chauhan banner")


def thumbnail(title: str, tagline: list[str], stack: str, color: str, kicker: str) -> str:
    w, h = 1200, 627
    lines = "".join(
        f'<text x="80" y="{318 + i * 46}" font-family="{MONO}" font-size="30" fill="{A.TEXT}">{t}</text>'
        for i, t in enumerate(tagline)
    )
    body = f"""
<rect width="{w}" height="{h}" fill="url(#space)"/>
{A.stars(w, h - 120, 110)}
{A.horizon(w, h, h - 120)}
{A.energy_core(w - 190, 250)}
<text x="80" y="110" font-family="{MONO}" font-size="20" fill="{A.DIM}" letter-spacing="5">{kicker}</text>
{A.glitch_text(78, 200, title, 54, spacing=3).replace(f'fill="{A.TEXT}" filter', f'fill="{color}" filter')}
<line x1="80" y1="236" x2="760" y2="236" stroke="url(#beam)" stroke-width="2.5"/>
{lines}
<text x="80" y="{h - 60}" font-family="{MONO}" font-size="22" fill="{A.DIM}">STACK ▸ <tspan fill="{A.TEXT}">{stack}</tspan></text>
<rect width="{w}" height="{h}" fill="url(#scanlines)"/>
<rect width="{w}" height="{h}" fill="url(#vignette)"/>
{A.frame(w, h, color=color, inset=18, size=40)}
"""
    return A.svg(w, h, body, title)


THUMBS = [
    ("feed-pipeline", "FEED PIPELINE", ["New data feed = one config line.", "Schema-drift checks, late-feed alerts,",
     "safe reruns, row-count audits."], "Airflow · BigQuery · GCS · Python", A.CYAN, "MODULE 01 // DATA ENGINEERING"),
    ("pii-masking", "PII MASKING", ["Same query, three results by role:", "real values, masked values, or denied.",
     "DLP scrubs PII from free text."], "BigQuery · Cloud DLP · Terraform", A.MAGENTA, "MODULE 02 // DATA SECURITY"),
    ("polite-scraper", "POLITE SCRAPER", ["robots.txt + per-site rate limits,", "backoff on 429s, resume after crash,",
     "alerts on layout changes."], "asyncio · httpx · SQLite", A.EMBER, "MODULE 03 // WEB DATA"),
    ("rag-assistant", "RAG ASSISTANT", ["Answers from your docs with citations,", "or says \"not found\" instead of",
     "guessing. 100% top-3 retrieval."], "FastAPI · pgvector · OpenAI", A.PLASMA, "MODULE 04 // AI"),
    ("chatcv", "CHATCV · LIVE", ["My portfolio site with a chatbot", "that answers questions about my",
     "experience. Try it live."], "n8n · FastAPI · OpenAI · Docker", A.CYAN, "LIVE DEMO // RAG"),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    cairosvg.svg2png(bytestring=freeze(banner()).encode(), write_to=str(OUT / "banner-1584x396.png"))
    for slug, title, tag, stack, color, kicker in THUMBS:
        cairosvg.svg2png(
            bytestring=freeze(thumbnail(title, tag, stack, color, kicker)).encode(),
            write_to=str(OUT / f"featured-{slug}.png"),
        )
    print(sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
