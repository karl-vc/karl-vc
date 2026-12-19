"""Builds the profile README artwork ("flight deck" theme).

    python scripts/build_pro.py

A restrained engineering-HUD look: near-black panels, hairline rules, one cool accent
(cyan) and one warm signal colour (amber) used only for status. Motion is slow and
functional: data packets moving through the pipeline, a rotating instrument ring,
a status light. Every SVG is self-contained (no web fonts, no external images) so it
renders the same inside GitHub's <img> sandbox.
"""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "assets" / "pro"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palette & type
BG = "#0a0e13"        # page
PANEL = "#0f151c"     # cards
PANEL2 = "#121a23"
LINE = "#1f2a36"      # hairlines
LINE2 = "#2b3947"
TEXT = "#e6edf3"
SUB = "#aab6c2"
MUTED = "#6b7a89"
ACCENT = "#5ec8e5"    # cool accent
ACCENT_D = "#2f7f96"
AMBER = "#e0a84b"     # status only
GREEN = "#3fb950"

SANS = "-apple-system,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"


def svg(w: int, h: int, body: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
        f"{COMMON_DEFS}\n{body}\n</svg>\n"
    )


COMMON_DEFS = f"""<defs>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{TEXT}" stroke-opacity="0.035" stroke-width="1"/>
  </pattern>
  <linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
  <linearGradient id="rule" x1="0" x2="1">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.9"/><stop offset="0.35" stop-color="{LINE2}"/><stop offset="1" stop-color="{LINE}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.22"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
</defs>"""


def frame(w: int, h: int, r: int = 10, fill: str = PANEL) -> str:
    """Panel with hairline border and corner ticks."""
    t = 14
    ticks = "".join(
        f'<path d="{d}" fill="none" stroke="{ACCENT}" stroke-width="1.4" stroke-opacity="0.75"/>'
        for d in (
            f"M1 {t}V1H{t}",
            f"M{w - t} 1H{w - 1}V{t}",
            f"M1 {h - t}V{h - 1}H{t}",
            f"M{w - t} {h - 1}H{w - 1}V{h - t}",
        )
    )
    return (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="{fill}" stroke="{LINE}"/>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="url(#grid)"/>{ticks}'
    )


def label(x, y, s, size=11, fill=MUTED, anchor="start", ls=1.6, weight=600):
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
        f'letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
    )


def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", family=SANS, ls=0):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{escape(s)}</text>'
    )


def status_dot(cx, cy, color=GREEN, r=4):
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="{color}" opacity="0.18">'
        f'<animate attributeName="opacity" values="0.05;0.3;0.05" dur="2.4s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
    )


def chip(x, y, s, color=SUB, border=LINE2, dot=None, pad=12, h=26, size=11):
    w = int(len(s) * size * 0.74) + pad * 2 + (14 if dot else 0)
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{PANEL2}" stroke="{border}"/>'
    tx = x + pad
    if dot:
        out += f'<circle cx="{x + pad + 3}" cy="{y + h / 2}" r="3.5" fill="{dot}"><animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></circle>'
        tx += 14
    tl = w - (tx - x) - pad
    out += (f'<text x="{tx}" y="{y + h / 2 + size * 0.36}" font-family="{MONO}" font-size="{size}" font-weight="600" '
            f'fill="{color}" textLength="{tl}" lengthAdjust="spacing">{escape(s)}</text>')
    return out, w


# ---------------------------------------------------------------- instrument ring
def instrument(cx, cy, R):
    """Rotating instrument cluster: tick ring, arc segments, inner gauge. Generic HUD, no IP."""
    parts = [f'<circle cx="{cx}" cy="{cy}" r="{R + 40}" fill="url(#glow)"/>']
    # outer tick ring (slow clockwise)
    ticks = []
    for i in range(120):
        a = math.radians(i * 3)
        long = i % 10 == 0
        r1, r2 = R, R - (12 if long else 6)
        ticks.append(
            f'<line x1="{cx + r1 * math.cos(a):.1f}" y1="{cy + r1 * math.sin(a):.1f}" '
            f'x2="{cx + r2 * math.cos(a):.1f}" y2="{cy + r2 * math.sin(a):.1f}" '
            f'stroke="{ACCENT if long else LINE2}" stroke-width="{1.4 if long else 1}" stroke-opacity="{0.9 if long else 0.8}"/>'
        )
    parts.append(
        f'<g>{"".join(ticks)}<animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="90s" repeatCount="indefinite"/></g>'
    )
    # segmented arcs (counter-rotating)
    def arc(r, a0, a1, color, w, op=1.0):
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        large = 1 if (a1 - a0) % 360 > 180 else 0
        return (
            f'<path d="M{p0[0]:.1f} {p0[1]:.1f} A{r} {r} 0 {large} 1 {p1[0]:.1f} {p1[1]:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-opacity="{op}"/>'
        )

    segs = "".join(arc(R - 26, a, a + 52, ACCENT, 2, 0.85) for a in range(0, 360, 72))
    parts.append(
        f'<g>{segs}<animateTransform attributeName="transform" type="rotate" '
        f'from="360 {cx} {cy}" to="0 {cx} {cy}" dur="48s" repeatCount="indefinite"/></g>'
    )
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{R - 40}" fill="none" stroke="{LINE2}"/>')
    # gauge: amber arc sweeping to a fixed reading
    parts.append(arc(R - 52, 140, 400, LINE, 6))
    parts.append(
        f'<path d="" fill="none"/>'
    )
    gauge_r = R - 52
    circ = 2 * math.pi * gauge_r
    sweep = circ * (230 / 360)
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="{gauge_r}" fill="none" stroke="{AMBER}" stroke-width="6" '
        f'stroke-linecap="round" stroke-dasharray="0 {circ:.1f}" transform="rotate(140 {cx} {cy})">'
        f'<animate attributeName="stroke-dasharray" values="0 {circ:.1f};{sweep:.1f} {circ:.1f}" dur="2.2s" '
        f'fill="freeze" calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/></circle>'
    )
    parts.append(text(cx, cy - 4, "4+", 40, TEXT, 600, "middle"))
    parts.append(label(cx, cy + 20, "YEARS IN PRODUCTION", 9, MUTED, "middle", 1.4))
    parts.append(label(cx, cy + 36, "GCP · PYTHON · AI", 9, ACCENT, "middle", 1.4))
    # sweep line
    parts.append(
        f'<g><line x1="{cx + R - 40}" y1="{cy}" x2="{cx + R - 2}" y2="{cy}" stroke="{ACCENT}" stroke-opacity="0.8" stroke-width="1.5"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="12s" repeatCount="indefinite"/></g>'
    )
    return "".join(parts)


# ---------------------------------------------------------------- 1. header
def header():
    W, H = 1200, 380
    b = [frame(W, H, 14, BG)]
    # right-side fade so grid recedes behind text
    b.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="14" fill="url(#fadeR)" opacity="0.0"/>')
    x = 64
    b.append(label(x, 86, "DATA PLATFORM ENGINEER  //  FREELANCE", 12, ACCENT, ls=2.4))
    b.append(text(x, 150, "Vishul Chauhan", 60, TEXT, 650, ls=-1))
    b.append(text(x, 192, "Data & AI Engineer building production pipelines on Google Cloud.", 20, SUB, 400))
    b.append(
        f'<rect x="{x}" y="221.5" width="560" height="1" fill="url(#rule)"/>'
    )
    lines = [
        ("Built the data platform for an SMBC-backed US digital bank:", TEXT),
        ("lake → warehouse → reporting, PII-safe, growing by TBs every month.", SUB),
    ]
    for i, (s, c) in enumerate(lines):
        b.append(text(x, 254 + i * 24, s, 15.5, c))
    cx = x
    for s, dot, col in (
        ("AVAILABLE FOR FREELANCE", AMBER, TEXT),
        ("CHANDIGARH, IN · UTC+05:30", None, SUB),
        ("GCP · BIGQUERY · AIRFLOW · DLP", None, SUB),
    ):
        c, w = chip(cx, 310, s, col, dot=dot)
        b.append(c)
        cx += w + 10
    # instrument on the right
    b.append(instrument(960, 190, 132))
    b.append(label(960, 356, "SYS.STATUS  NOMINAL", 10, MUTED, "middle", 2))
    return svg(W, H, "".join(b), "Vishul Chauhan, Data & AI Engineer")


# ---------------------------------------------------------------- 2. section rules
def section(num: str, title: str, note: str = ""):
    W, H = 1200, 56
    b = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{BG}" stroke="{LINE}"/>']
    b.append(f'<rect x="0" y="14" width="3" height="28" fill="{ACCENT}"/>')
    b.append(label(22, 33, num, 13, ACCENT, ls=2))
    b.append(text(60, 34, title.upper(), 15, TEXT, 650, family=SANS, ls=2.2))
    tw = 60 + len(title) * 12.6
    nw = len(note) * 7.4 + 40 if note else 24
    b.append(f'<rect x="{tw + 18}" y="28.5" width="{W - nw - tw - 18}" height="1" fill="url(#rule)"/>')
    if note:
        b.append(label(W - 22, 33, note, 10.5, MUTED, "end", 1.4))
    return svg(W, H, "".join(b), f"{num} {title}")


# ---------------------------------------------------------------- 3. impact metrics
def metrics():
    W, H = 1200, 168
    items = [
        ("TBs", "/ month", "warehouse growth", "SMBC-backed US digital bank"),
        ("3", "layers", "PII control", "Cloud DLP · masking · IAM"),
        ("6–8", "insurers", "claims bots in prod", "100–200 claims/day at launch"),
        ("5", "engineers", "team led", "RPA platform, built from scratch"),
    ]
    gap, w = 16, (W - 3 * 16) / 4
    b = []
    for i, (big, unit, what, ctx) in enumerate(items):
        x = i * (w + gap)
        b.append(f'<g transform="translate({x:.1f},0)">{frame(int(w), H, 10)}')
        b.append(label(22, 34, f"KPI.0{i + 1}", 10, MUTED, ls=1.8))
        b.append(status_dot(int(w) - 24, 30, ACCENT if i else AMBER, 3))
        b.append(text(22, 92, big, 46, TEXT, 650, ls=-1))
        bw = len(big) * 27 + 30
        b.append(text(bw, 92, unit, 15, ACCENT, 500))
        b.append(text(22, 122, what, 14.5, SUB, 500))
        b.append(label(22, 146, ctx.upper(), 9.5, MUTED, ls=1.1, weight=500))
        b.append("</g>")
    return svg(W, H, "".join(b), "Impact: TBs per month warehouse growth, 3-layer PII control, 6 to 8 insurer portals automated, team of 5 led")


# ---------------------------------------------------------------- 4. reference architecture
def architecture():
    W, H = 1200, 370
    b = [frame(W, H, 12)]
    b.append(label(28, 38, "REFERENCE ARCHITECTURE  ·  HOW I BUILD BANK-GRADE PIPELINES ON GCP", 11, MUTED, ls=1.8))
    b.append(status_dot(W - 120, 34, GREEN, 3))
    b.append(label(W - 108, 38, "LIVE FLOW", 10, GREEN, ls=1.8))

    nodes = [  # x, title, subtitle lines, accent?
        (40, "SOURCES", ["Core-bank feeds", "Partner APIs", "Files / SFTP"]),
        (232, "LANDING", ["GCS buckets", "IAM per bucket", "Object versioning"]),
        (424, "ORCHESTRATE", ["Cloud Composer", "Config-driven DAGs", "SLA + Splunk alerts"]),
        (616, "PROTECT", ["Cloud DLP", "De-identify PII", "Before load"]),
        (808, "WAREHOUSE", ["BigQuery", "raw → curated → marts", "Policy-tag masking"]),
        (1000, "SERVE", ["Reporting", "ML / forecasting", "RAG over docs"]),
    ]
    nw, nh, ny = 160, 150, 72
    centers = []
    for i, (x, t, subs) in enumerate(nodes):
        hot = t in ("PROTECT", "WAREHOUSE")
        stroke = ACCENT if hot else LINE2
        b.append(f'<rect x="{x}" y="{ny}" width="{nw}" height="{nh}" rx="10" fill="{PANEL2}" stroke="{stroke}" stroke-opacity="{0.9 if hot else 1}"/>')
        b.append(f'<rect x="{x}" y="{ny}" width="{nw}" height="3" rx="1.5" fill="{ACCENT if hot else LINE2}"/>')
        b.append(label(x + 16, ny + 30, f"0{i + 1}", 10, ACCENT if hot else MUTED, ls=1.6))
        b.append(text(x + 16, ny + 54, t.title(), 16, TEXT, 600))
        for j, s in enumerate(subs):
            b.append(text(x + 16, ny + 82 + j * 21, s, 12.5, SUB if j == 0 else MUTED, 500 if j == 0 else 400))
        centers.append((x + nw, x))
    # connectors + packets
    py = ny + nh / 2
    for i in range(len(nodes) - 1):
        x1 = centers[i][0]
        x2 = centers[i + 1][1]
        pid = f"p{i}"
        b.append(f'<path id="{pid}" d="M{x1} {py} H{x2}" stroke="{LINE2}" stroke-width="1.5" stroke-dasharray="3 4"/>')
        b.append(f'<path d="M{x2 - 7} {py - 4} L{x2} {py} L{x2 - 7} {py + 4}" fill="none" stroke="{LINE2}" stroke-width="1.5"/>')
        for k in range(2):
            b.append(
                f'<circle r="2.6" fill="{ACCENT}"><animateMotion dur="2.4s" begin="{i * 0.35 + k * 1.2:.2f}s" repeatCount="indefinite">'
                f'<mpath href="#{pid}"/></animateMotion><animate attributeName="opacity" values="0;1;1;0" dur="2.4s" begin="{i * 0.35 + k * 1.2:.2f}s" repeatCount="indefinite"/></circle>'
            )
    # governance rail
    gy = 250
    b.append(f'<rect x="232" y="{gy}" width="936" height="40" rx="8" fill="none" stroke="{LINE}" stroke-dasharray="2 4"/>')
    b.append(label(250, gy + 25, "GOVERNANCE", 10, AMBER, ls=1.8))
    b.append(text(352, gy + 25, "IAM least-privilege  ·  column-level masking by role  ·  audit row counts per run  ·  point-in-time backups to versioned Parquet", 12.5, SUB))
    b.append(label(40, 338, "Scale: many internal + external DAGs, warehouse growing by TBs/month.  Same patterns, open-sourced below.", 10.5, MUTED, ls=0.6, weight=500))
    return svg(W, H, "".join(b), "Reference architecture: sources to GCS landing, Cloud Composer orchestration, Cloud DLP protection, BigQuery warehouse with policy tags, serving reporting, ML and RAG")


# ---------------------------------------------------------------- 5. project cards
PROJECTS = [
    (
        "airflow-bigquery-feed-pipeline",
        "Feed ingestion framework",
        "One YAML entry = one new production feed. DAG factory for GCS → BigQuery.",
        ["Idempotent partition loads (WRITE_TRUNCATE)", "Schema validation + row-count audit", "Late-feed SLA alerts"],
        "Airflow · BigQuery · GCS · Python",
        "flow",
    ),
    (
        "bigquery-pii-masking",
        "PII masking, as code",
        "Same table, three views: raw for data-access roles, masked for analysts, denied for the rest.",
        ["Policy tags + data policies in Terraform", "Cloud DLP de-identification of free text", "terraform validate in CI"],
        "BigQuery · Cloud DLP · Terraform · IAM",
        "shield",
    ),
    (
        "polite-async-scraper",
        "Resumable async crawler",
        "Collects at scale without getting blocked; resumes exactly where it crashed.",
        ["Per-host throttling, Retry-After backoff", "robots.txt (RFC 9309) aware", "Layout-drift detection"],
        "asyncio · httpx · SQLite · Python",
        "nodes",
    ),
    (
        "rag-docs-assistant",
        "Retrieval with receipts",
        "Answers only from your documents, cites every claim, refuses when unsure.",
        ["pgvector HNSW retrieval", "Eval in CI: hit@3 100%, MRR 0.96", "Refusal threshold, no guessing"],
        "FastAPI · pgvector · Postgres · Docker",
        "doc",
    ),
]


def glyph(kind, x, y):
    s = f'stroke="{ACCENT}" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "flow":
        return (f'<g transform="translate({x},{y})"><rect x="0" y="10" width="14" height="14" rx="3" {s}/>'
                f'<rect x="26" y="0" width="14" height="14" rx="3" {s}/><rect x="26" y="20" width="14" height="14" rx="3" {s}/>'
                f'<path d="M14 17H20V7H26M20 17V27H26" {s}/></g>')
    if kind == "shield":
        return (f'<g transform="translate({x},{y})"><path d="M18 2L32 8V17C32 25 26 31 18 34C10 31 4 25 4 17V8Z" {s}/>'
                f'<path d="M12 18L16 22L24 13" {s}/></g>')
    if kind == "nodes":
        return (f'<g transform="translate({x},{y})"><circle cx="6" cy="18" r="4" {s}/><circle cx="30" cy="6" r="4" {s}/>'
                f'<circle cx="30" cy="30" r="4" {s}/><path d="M10 16L26 8M10 20L26 28M30 10V26" {s}/></g>')
    return (f'<g transform="translate({x},{y})"><path d="M6 2H22L30 10V34H6Z" {s}/><path d="M22 2V10H30M11 17H25M11 23H25M11 29H19" {s}/></g>')


def card(repo, title, pitch, bullets, stack, kind):
    W, H = 590, 262
    b = [frame(W, H, 12)]
    b.append(glyph(kind, 26, 26))
    b.append(label(78, 38, repo, 11, ACCENT, ls=0.6, weight=500))
    b.append(text(78, 62, title, 19, TEXT, 650))
    b.append(status_dot(W - 92, 36, GREEN, 3))
    b.append(label(W - 80, 40, "CI PASSING", 9.5, GREEN, ls=1.4))
    # wrap pitch
    words, line, rows = pitch.split(), "", []
    for w in words:
        if len(line) + len(w) > 70:
            rows.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    rows.append(line)
    for i, r in enumerate(rows[:2]):
        b.append(text(26, 100 + i * 21, r, 13.5, SUB))
    y0 = 100 + len(rows[:2]) * 21 + 14
    b.append(f'<line x1="26" y1="{y0 - 8}" x2="{W - 26}" y2="{y0 - 8}" stroke="{LINE}"/>')
    for i, t in enumerate(bullets):
        yy = y0 + 16 + i * 22
        b.append(f'<rect x="28" y="{yy - 8}" width="6" height="6" fill="{ACCENT}" opacity="0.85"/>')
        b.append(text(44, yy, t, 13, TEXT if i == 0 else SUB))
    b.append(label(26, H - 22, stack.upper(), 9.5, MUTED, ls=1.2, weight=500))
    b.append(label(W - 26, H - 22, "VIEW REPO →", 9.5, ACCENT, "end", 1.4))
    return svg(W, H, "".join(b), f"{repo}: {title}")


# ---------------------------------------------------------------- 6. stack matrix
def stack():
    W = 1200
    cols = [
        ("DATA PLATFORM", ["BigQuery", "Cloud Composer / Airflow", "Dataflow", "Pub/Sub", "GCS", "PySpark", "Fact / dimension modelling"]),
        ("SECURITY & INFRA", ["Cloud DLP", "IAM · policy tags", "Terraform", "Docker", "GitHub Actions CI", "AWS Lambda · SQS", "Cloud Run"]),
        ("BACKEND & AI", ["Python", "FastAPI", "Django / DRF", "PostgreSQL · pgvector", "OpenAI API · RAG", "BigQuery ML", "n8n"]),
        ("AUTOMATION", ["asyncio · aiohttp / httpx", "Selenium RPA", "Scrapers at scale", "Data quality checks", "Backfills & SLAs", "Observability · Splunk", "Pytest"]),
    ]
    gap, cw = 16, (W - 3 * 16) / 4
    H = 60 + 7 * 30 + 20
    b = []
    for i, (head, items) in enumerate(cols):
        x = i * (cw + gap)
        b.append(f'<g transform="translate({x:.1f},0)">{frame(int(cw), H, 10)}')
        b.append(label(22, 36, head, 10.5, ACCENT, ls=2))
        b.append(f'<line x1="22" y1="48" x2="{int(cw) - 22}" y2="48" stroke="{LINE}"/>')
        for j, it in enumerate(items):
            yy = 76 + j * 30
            b.append(f'<path d="M22 {yy - 4}H30" stroke="{LINE2}" stroke-width="1.4"/>')
            b.append(text(40, yy, it, 13.5, TEXT if j < 3 else SUB, 500 if j < 3 else 400))
        b.append("</g>")
    return svg(W, H, "".join(b), "Stack: " + "; ".join(h + ": " + ", ".join(i) for h, i in cols))


# ---------------------------------------------------------------- 7. footer
def footer():
    W, H = 1200, 56
    b = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{BG}" stroke="{LINE}"/>']
    b.append(label(22, 33, "VISHUL CHAUHAN  ·  DATA & AI ENGINEER", 10.5, MUTED, ls=2))
    b.append(status_dot(W - 22 - 290 - 14, 29, AMBER, 3))
    b.append(f'<text x="{W - 22 - 290}" y="33" font-family="{MONO}" font-size="10.5" font-weight="600" fill="{SUB}" textLength="290" lengthAdjust="spacing">OPEN TO FREELANCE &amp; FULL-TIME</text>')
    return svg(W, H, "".join(b), "Open to freelance and full-time roles")


def main():
    files = {
        "header.svg": header(),
        "metrics.svg": metrics(),
        "architecture.svg": architecture(),
        "stack.svg": stack(),
        "footer.svg": footer(),
        "s01.svg": section("01", "Impact", "VERIFIED IN PRODUCTION"),
        "s02.svg": section("02", "How I build", "GCP REFERENCE DESIGN"),
        "s03.svg": section("03", "Selected work", "OPEN SOURCE · TESTED · CI"),
        "s04.svg": section("04", "Toolkit", "DAILY DRIVERS"),
    }
    for p in PROJECTS:
        files[f"card-{p[0]}.svg"] = card(*p)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
