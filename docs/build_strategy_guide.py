"""Build docs/STRATEGY_GUIDE.html: the strategy guide with every example trade and its charts, in one file.

Sources: docs/STRATEGY_GUIDE.md (the rules), journal/trades/*.yaml (the trader's accounts), exports/kb.json (the
results computed by ./tj build) and journal/charts/ (the trader's screenshots, re-encoded as WebP and embedded).
Run ./tj build first so kb.json is current. Needs Pillow, Markdown and PyYAML:

    python3 docs/build_strategy_guide.py
"""
from __future__ import annotations

import base64
import html
import io
import json
import re
from pathlib import Path

import markdown
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "STRATEGY_GUIDE.html"
MAX_WIDTH = 1600
QUALITY = 82

GROUPS = [
    ("sd-taken", "Supply & Demand + Structure: trades taken",
     lambda t: t["strategy"]["id"] == "supply-demand-structure" and t["status"] == "closed"),
    ("sd-missed", "Supply & Demand + Structure: missed and not taken (results are COUNTERFACTUAL)",
     lambda t: t["strategy"]["id"] == "supply-demand-structure" and t["status"] in ("missed", "not_taken")),
    ("kl", "Key Level S/R",
     lambda t: t["strategy"]["id"] == "key-level-sr"),
]
DRAWINGS = [("EX-2026-10-20-hype-failed-reclaim.png", "The failed reclaim, as the trader drew it (2026-10-20)",
             "\"ignore anything about prices and chart, I want you to focus only on the drawing for you to undertand, "
             "asset and prices are irrelevant. I showed you how it practically works.\" Equal lows form; price breaks "
             "below them (the sweep); price comes back to the swept level and fails to reclaim it; the short on that "
             "retest, the stop above the latest high before the break. Only at a key level.")]


def esc(text) -> str:
    return html.escape("" if text is None else str(text))


def para(text: str | None) -> str:
    """Hard-wrapped journal text -> paragraphs."""
    if not text or not str(text).strip():
        return ""
    blocks = re.split(r"\n\s*\n", str(text).strip())
    return "".join(f"<p>{esc(' '.join(b.split()))}</p>" for b in blocks)


def image_uri(path: Path) -> str:
    img = Image.open(path)
    img = img.convert("RGB")
    if img.width > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, round(img.height * MAX_WIDTH / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=QUALITY, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def chart_caption(name: str) -> str:
    stem = Path(name).stem
    parts = stem.split("-")[3:] if stem.startswith("T-") else stem.split("-")
    return " ".join(parts) or stem


def fmt_r(value) -> str:
    return "n/a" if value is None else f"{value:+.2f}R"


def link_ids(fragment: str, known: set[str]) -> str:
    return re.sub(r"\b(T-\d{4})\b", lambda m: f'<a href="#{m.group(1)}">{m.group(1)}</a>' if m.group(1) in known
                  else m.group(1), fragment)


def card(t: dict, kb_trade: dict) -> str:
    d = kb_trade.get("derived") or {}
    plan, risk, rev, tf = t.get("plan") or {}, t.get("risk") or {}, t.get("review") or {}, t.get("timeframes") or {}
    if t["status"] == "closed":
        result = f'<span class="{"win" if (d.get("r") or 0) > 0 else "loss"}">{fmt_r(d.get("r"))}</span>'
        label = esc(d.get("label") or "")
    else:
        hyp = (t.get("result") or {}).get("hypothetical_r")
        result = f'<span class="cf">{fmt_r(hyp)} COUNTERFACTUAL</span>' if hyp is not None else '<span class="cf">no result</span>'
        label = esc({"missed": "Missed", "not_taken": "Not taken"}.get(t["status"], t["status"]))
    targets = ", ".join(str(x) for x in plan.get("targets") or []) or "n/a"
    chain = " → ".join(tf.get("chain") or []) or "n/a"
    facts = [
        ("Strategy", f'{esc(t["strategy"]["id"])} v{esc(t["strategy"]["version"])}'),
        ("Entry model", esc(plan.get("entry_model") or "n/a")),
        ("Timeframes", esc(chain) + (f' (detail {esc(", ".join(tf.get("detail")))})' if tf.get("detail") else "")),
        ("Entry / stop / target", f'{esc(plan.get("entry"))} / {esc(plan.get("stop"))} / {esc(targets)}'),
        ("Planned R:R", esc(", ".join(f"{x:.2f}R" for x in d.get("planned_rr") or []) or "n/a")),
        ("Risk / leverage", f'{esc(risk.get("risk_pct") if risk.get("risk_pct") is not None else "n/a")}% / '
                            f'{esc(str(risk.get("leverage")) + "x" if risk.get("leverage") else "n/a")}'),
        ("Your grade", esc(rev.get("trader_grade") or "n/a")),
        ("Setups", esc(", ".join(t.get("setups") or []) or "n/a")),
    ]
    facts_html = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts)
    charts = "".join(
        f'<figure><img loading="lazy" src="{image_uri(ROOT / c)}" alt="{esc(t["id"])} chart {esc(chart_caption(c))}">'
        f'<figcaption>{esc(chart_caption(c))}</figcaption></figure>'
        for c in (t.get("evidence") or {}).get("charts") or [] if (ROOT / c).exists())
    sections = [("Your account, before the outcome", para((t.get("journal") or {}).get("before"))),
                ("While in the trade", para((t.get("journal") or {}).get("during"))),
                ("Afterwards", para((t.get("journal") or {}).get("after"))),
                ("What it teaches", para(rev.get("lesson")))]
    body = "".join(f"<h4>{h}</h4>{c}" for h, c in sections if c)
    title = f'{esc(t["id"])} · {esc(t["asset"])} {esc(t["direction"])}'
    return (f'<article class="trade" id="{esc(t["id"])}"><header><h3>{title}</h3>'
            f'<div class="badges"><span class="grade">{esc(rev.get("trader_grade") or "–")}</span>{result}'
            f'<span class="label">{label}</span></div></header>'
            f'<dl>{facts_html}</dl><div class="charts">{charts}</div><div class="text">{body}</div></article>')


def main() -> None:
    kb = json.loads((ROOT / "exports" / "kb.json").read_text())
    kb_trades = {t["id"]: t for t in kb["trades"]}
    trades = [yaml.safe_load(p.read_text()) for p in sorted((ROOT / "journal" / "trades").glob("T-*.yaml"))]
    known = {t["id"] for t in trades}

    guide_md = (ROOT / "docs" / "STRATEGY_GUIDE.md").read_text()
    guide_html = markdown.markdown(guide_md, extensions=["tables"])
    guide_html = link_ids(guide_html, known)

    parts, toc = [], []
    for gid, heading, test in GROUPS:
        group = [t for t in trades if test(t)]
        if not group:
            continue
        toc.append(f'<li><a href="#{gid}">{esc(heading)}</a> ({len(group)})</li>')
        parts.append(f'<section class="group" id="{gid}"><h2>{esc(heading)}</h2>'
                     + "".join(card(t, kb_trades.get(t["id"], {})) for t in group) + "</section>")
    drawings = "".join(
        f'<article class="trade" id="drawing-{i}"><header><h3>{esc(title)}</h3></header>'
        f'<div class="charts"><figure><img loading="lazy" src="{image_uri(ROOT / "journal" / "charts" / name)}" '
        f'alt="{esc(title)}"><figcaption>a drawing; prices and asset irrelevant</figcaption></figure></div>'
        f'<div class="text"><p>{esc(text)}</p></div></article>'
        for i, (name, title, text) in enumerate(DRAWINGS, 1) if (ROOT / "journal" / "charts" / name).exists())
    if drawings:
        toc.append('<li><a href="#drawings">Drawings</a></li>')
        parts.append(f'<section class="group" id="drawings"><h2>Drawings</h2>{drawings}</section>')

    doc = TEMPLATE.replace("{{GUIDE}}", guide_html).replace("{{TOC}}", "".join(toc)).replace("{{EXAMPLES}}", "".join(parts))
    OUT.write_text(doc)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024 / 1024:.1f} MiB, {len(trades)} trades)")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Strategy Guide</title>
<style>
:root { --bg:#f6f6f4; --fg:#1d1d1f; --muted:#5f6368; --card:#ffffff; --line:#dedede; --accent:#7b3fa0;
        --win:#1f7a4d; --loss:#b3261e; --cf:#8a6d1f; --code:#efefec; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
        --bg:#121214; --fg:#e8e8ea; --muted:#a0a0a8; --card:#1c1c20; --line:#303036; --accent:#c48ef0;
        --win:#5fd39b; --loss:#ff8a80; --cf:#e0c070; --code:#26262b; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }
main { max-width:1100px; margin:0 auto; padding:24px 16px 80px; }
h1 { font-size:2rem; margin:.2em 0 .4em; }
h2 { font-size:1.5rem; margin:2.2em 0 .6em; padding-top:.4em; border-top:2px solid var(--accent); }
h3 { font-size:1.2rem; margin:1.6em 0 .4em; }
h4 { font-size:1rem; margin:1.2em 0 .3em; color:var(--accent); }
a { color:var(--accent); }
code { background:var(--code); padding:.1em .35em; border-radius:4px; font-size:.92em; }
blockquote { margin:1em 0; padding:.6em 1em; border-left:4px solid var(--accent); background:var(--card); }
table { border-collapse:collapse; width:100%; margin:1em 0; font-size:.94rem; display:block; overflow-x:auto; }
th, td { border:1px solid var(--line); padding:.4em .6em; text-align:left; vertical-align:top; }
th { background:var(--card); }
nav.toc { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px 18px; margin:1em 0; }
.trade { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px; margin:22px 0; }
.trade header { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:8px; }
.trade h3 { margin:0; }
.badges { display:flex; flex-wrap:wrap; gap:8px; align-items:center; font-weight:600; }
.badges .grade { border:2px solid var(--accent); color:var(--accent); border-radius:6px; padding:0 8px; }
.win { color:var(--win); } .loss { color:var(--loss); } .cf { color:var(--cf); }
.badges .label { font-weight:400; color:var(--muted); font-size:.9rem; }
dl { display:grid; grid-template-columns:max-content 1fr; gap:4px 14px; margin:14px 0; font-size:.93rem; }
dt { color:var(--muted); } dd { margin:0; overflow-wrap:anywhere; }
.charts { display:grid; gap:12px; margin:12px 0; }
figure { margin:0; } figure img { width:100%; height:auto; border-radius:8px; border:1px solid var(--line); display:block; }
figcaption { font-size:.85rem; color:var(--muted); margin-top:4px; }
.text p { margin:.4em 0; }
@media (max-width:600px) { dl { grid-template-columns:1fr; } dt { margin-top:6px; } }
</style>
</head>
<body>
<main>
{{GUIDE}}
<h2 id="examples">Examples, as you sent them</h2>
<p>Every trade you sent, with your charts and your own account. Trade IDs in the guide above link here. Results are
computed by <code>./tj</code>; missed and not-taken trades are COUNTERFACTUAL and excluded from every statistic.</p>
<nav class="toc"><ul>{{TOC}}</ul></nav>
{{EXAMPLES}}
</main>
</body>
</html>
"""

if __name__ == "__main__":
    main()
