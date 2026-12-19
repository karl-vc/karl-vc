"""LinkedIn banner + Featured thumbnails in the same "flight deck" style as the GitHub profile.

    python scripts/build_linkedin_pro.py     # writes PNGs to linkedin/pro/

LinkedIn needs raster images, so the SVGs are drawn static (animations frozen at their
end state) and rasterised with rsvg-convert.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_pro as P  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "linkedin" / "pro"
OUT.mkdir(parents=True, exist_ok=True)


def freeze(svg: str) -> str:
    """Drop SMIL so the raster shows the finished state (gauge filled, packets hidden)."""
    svg = re.sub(r'stroke-dasharray="0 ([\d.]+)"(?=[^>]*rotate\(140)', lambda m: f'stroke-dasharray="{float(m.group(1)) * 230 / 360:.1f} {m.group(1)}"', svg)
    svg = re.sub(r"<animate[^>]*/>", "", svg)
    svg = re.sub(r"<animateTransform[^>]*/>", "", svg)
    svg = re.sub(r'<circle r="2.6"[^>]*>.*?</circle>', "", svg, flags=re.S)
    return svg


def banner() -> str:
    W, H = 1584, 396
    b = [f'<rect width="{W}" height="{H}" fill="{P.BG}"/><rect width="{W}" height="{H}" fill="url(#grid)"/>']
    # Profile photo sits over the bottom-left ~ (0..430, 200..396): keep content right of x=470.
    x = 500
    b.append(P.label(x, 92, "DATA PLATFORM ENGINEER  //  GCP  //  PYTHON", 14, P.ACCENT, ls=2.6))
    b.append(P.text(x, 160, "Building data pipelines teams can trust.", 40, P.TEXT, 650, ls=-0.8))
    b.append(f'<rect x="{x}" y="186" width="620" height="1" fill="url(#rule)"/>')
    b.append(P.text(x, 226, "Built the data platform for an SMBC-backed US digital bank:", 20, P.TEXT))
    b.append(P.text(x, 256, "lake → warehouse → reporting, PII-safe, growing by TBs every month.", 20, P.SUB))
    cx = x
    for s, dot, col in (
        ("AVAILABLE FOR FREELANCE", P.AMBER, P.TEXT),
        ("BIGQUERY · AIRFLOW · DATAFLOW · DLP", None, P.SUB),
        ("RAG & AI AUTOMATION", None, P.SUB),
    ):
        c, w = P.chip(cx, 296, s, col, dot=dot, h=30, size=12)
        b.append(c)
        cx += w + 12
    b.append(P.instrument(1418, 198, 128))
    # corner ticks
    t = 18
    for d in (f"M14 {14 + t}V14H{14 + t}", f"M{W - 14 - t} 14H{W - 14}V{14 + t}", f"M{W - 14} {H - 14 - t}V{H - 14}H{W - 14 - t}"):
        b.append(f'<path d="{d}" fill="none" stroke="{P.ACCENT}" stroke-width="1.6" stroke-opacity="0.75"/>')
    return freeze(P.svg(W, H, "".join(b), "LinkedIn banner"))


THUMBS = [
    ("chatcv", "ChatCV", "Ask my portfolio anything", "Live RAG chatbot over my own documents.", ["Answers grounded in my docs", "Built and self-hosted end to end", "chatcv.duckdns.org"], "FASTAPI · N8N · OPENAI API · DOCKER", "doc", "LIVE"),
    ("feed-pipeline", "Feed Pipeline", "One config, many feeds", "DAG factory for GCS → BigQuery ingestion.", ["Idempotent partition loads", "Schema + row-count audit", "Late-feed SLA alerts"], "AIRFLOW · BIGQUERY · GCS · PYTHON", "flow", "CI PASSING"),
    ("pii-masking", "PII Masking", "One table, three views by role", "Column-level PII control, defined as code.", ["Policy tags + data policies (Terraform)", "Cloud DLP for free text", "Raw / masked / denied by role"], "BIGQUERY · CLOUD DLP · TERRAFORM · IAM", "shield", "CI PASSING"),
    ("polite-scraper", "Polite Scraper", "Scale without getting blocked", "Resumable async crawler with per-site limits.", ["robots.txt + Retry-After aware", "Resumes exactly where it crashed", "Alerts on layout changes"], "ASYNCIO · HTTPX · SQLITE · PYTHON", "nodes", "CI PASSING"),
    ("rag-assistant", "RAG Docs Assistant", "Answers with citations", "Q&A over your docs that refuses to guess.", ["pgvector HNSW retrieval", "Eval in CI: hit@3 100%", "Cites every answer"], "FASTAPI · PGVECTOR · POSTGRES · DOCKER", "doc", "CI PASSING"),
]


def thumb(slug, name, title, pitch, bullets, stack, kind, status) -> str:
    W, H = 1200, 627
    b = [P.frame(W, H, 16, P.BG)]
    b.append(f'<g transform="translate(64,64) scale(2)">{P.glyph(kind, 0, 0)}</g>')
    b.append(P.label(150, 92, name.upper(), 16, P.ACCENT, ls=3))
    b.append(P.status_dot(W - 230, 86, P.GREEN, 5))
    b.append(P.label(W - 212, 92, status, 15, P.GREEN, ls=2))
    b.append(P.text(64, 230, title, 62, P.TEXT, 650, ls=-1.2))
    b.append(P.text(64, 286, pitch, 28, P.SUB))
    b.append(f'<rect x="64" y="326" width="1072" height="1" fill="url(#rule)"/>')
    for i, t in enumerate(bullets):
        y = 390 + i * 52
        b.append(f'<rect x="66" y="{y - 14}" width="12" height="12" fill="{P.ACCENT}"/>')
        b.append(P.text(98, y, t, 26, P.TEXT if i == 0 else P.SUB))
    b.append(P.label(64, H - 48, stack, 15, P.MUTED, ls=2))
    b.append(P.label(W - 64, H - 48, "VISHUL CHAUHAN", 15, P.MUTED, "end", 2.4))
    return freeze(P.svg(W, H, "".join(b), name))


def render(name: str, svg: str):
    src = OUT / f"{name}.svg"
    src.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-o", str(OUT / f"{name}.png"), str(src)], check=True)


if __name__ == "__main__":
    render("banner-1584x396", banner())
    for t in THUMBS:
        render(f"featured-{t[0]}", thumb(*t))
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
