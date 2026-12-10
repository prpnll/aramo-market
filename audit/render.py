"""Renders audit/rows.json as reports/<date>-intent-audit.md and audit/out/index.html."""
import html
import json
import os
import sys
from collections import Counter

VERDICTS = ["met", "partly", "not yet", "UNKNOWN"]
THEMES = ["how-we-work", "data", "alerts", "scrolling plays", "recovery", "ledger", "site", "cost"]
SLUG = {"met": "met", "partly": "partly", "not yet": "notyet", "UNKNOWN": "unknown"}


def counts(rows):
    c = Counter(r["verdict"] for r in rows)
    return " · ".join(f"{v} {c.get(v, 0)}" for v in VERDICTS)


def _src(r):
    return "; ".join(f"{s['doc']} {s['locator']}" for s in r["sources"])


def _ev(r):
    return "; ".join(f"{e['ref']} ({e['checked_at']})" for e in r.get("evidence") or [])


def M(s):
    """Escape markdown markup in text taken from rows."""
    out = str(s)
    for ch in "\\`*_[]<>":
        out = out.replace(ch, "\\" + ch)
    return out


def render_markdown(rows, snapshot_time, headline=None, gaps=()):
    out = ["# Intent audit", "",
           f"Live checks: {snapshot_time}. Read-only. {len(rows)} statements of Ryan's intent.", "",
           f"**{counts(rows)}**", ""]
    if headline:
        out += [headline, ""]
    if gaps:
        out += ["## Biggest gaps", ""] + [f"- {M(g)}" for g in gaps] + [""]
    by = {}
    for r in rows:
        by.setdefault(r["theme"], []).append(r)
    for t in THEMES:
        if t not in by:
            continue
        out += [f"## {t}", f"_{counts(by[t])}_", ""]
        for r in by[t]:
            out.append(f"- <a id=\"{r['id']}\"></a>**{r['id']} · {r['verdict']}** — \"{M(r['quote'])}\"")
            out.append(f"  - Sources: {_src(r)}")
            out.append(f"  - Today: {M(r['today'])}")
            if r.get("evidence"):
                out.append(f"  - Evidence: {_ev(r)}")
            if r.get("where_looked"):
                out.append(f"  - Where I looked: {M(r['where_looked'])}")
            if r.get("drift"):
                out.append(f"  - drift: {M(r['drift']['summary_doc'])} — {M(r['drift']['what_changed'])}")
            if r.get("conflicts_with"):
                out.append("  - Conflicts with: " + ", ".join(f"[{c}](#{c})" for c in r["conflicts_with"]))
        out.append("")
    return "\n".join(out)


E = lambda s: html.escape(str(s), quote=True)  # noqa: E731


def _card(r):
    docs = sorted({s["doc"] for s in r["sources"]})
    parts = [f'<article class="row" id="{E(r["id"])}" data-verdict="{E(r["verdict"])}" '
             f'data-theme="{E(r["theme"])}" data-source="{E(" ".join(docs))}">',
             f'<div class="rh"><span class="v v-{SLUG[r["verdict"]]}">{E(r["verdict"])}</span>'
             f'<span class="id">{E(r["id"])}</span><span class="th">{E(r["theme"])}</span></div>',
             f'<blockquote>{E(r["quote"])}</blockquote>',
             f'<p class="today">{E(r["today"])}</p>',
             f'<p class="meta"><b>Sources</b> {E(_src(r))}</p>']
    if r.get("evidence"):
        parts.append(f'<p class="meta"><b>Evidence</b> {E(_ev(r))}</p>')
    if r.get("where_looked"):
        parts.append(f'<p class="meta"><b>Where I looked</b> {E(r["where_looked"])}</p>')
    if r.get("drift"):
        parts.append(f'<p class="drift">drift: {E(r["drift"]["summary_doc"])} — {E(r["drift"]["what_changed"])}</p>')
    if r.get("conflicts_with"):
        links = ", ".join(f'<a href="#{E(c)}">{E(c)}</a>' for c in r["conflicts_with"])
        parts.append(f'<p class="meta"><b>Conflicts with</b> {links}</p>')
    parts.append("</article>")
    return "".join(parts)


def _tally(rows):
    by = {}
    for r in rows:
        by.setdefault(r["theme"], Counter())[r["verdict"]] += 1
    out = []
    for t in THEMES:
        if t not in by:
            continue
        c, n = by[t], sum(by[t].values())
        segs = "".join(f'<i class="s v-{SLUG[v]}" style="width:{100 * c[v] / n:.2f}%" title="{E(v)} {c[v]}">'
                       f'{c[v] if c[v] else ""}</i>' for v in VERDICTS if c[v])
        out.append(f'<div class="tr"><span class="tl">{E(t)}</span><span class="bar">{segs}</span><span class="tn">{n}</span></div>')
    return "".join(out)


def render_html(rows, snapshot_time, headline=None, gaps=()):
    c = Counter(r["verdict"] for r in rows)
    docs = sorted({s["doc"] for r in rows for s in r["sources"]})
    opt = lambda vals: "".join(f'<option value="{E(x)}">{E(x)}</option>' for x in vals)  # noqa: E731
    figs = "".join(f'<div class="fig-n f-{SLUG[v]}"><b>{c.get(v, 0)}</b><span>{E(v)}</span></div>' for v in VERDICTS)
    gap_html = "".join(f"<li>{E(g)}</li>" for g in gaps)
    head = E(headline or f"{c.get('met', 0)} of {len(rows)} statements met")
    return TEMPLATE.format(
        head=head, n=len(rows), snap=E(snapshot_time), figs=figs, tally=_tally(rows),
        gaps=(f'<section class="gaps"><h2>Biggest gaps</h2><ol>{gap_html}</ol></section>' if gaps else ""),
        vopt=opt(VERDICTS), topt=opt([t for t in THEMES if any(r["theme"] == t for r in rows)]),
        sopt=opt(docs), cards="".join(_card(r) for r in rows))


TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Intent audit</title>
<meta name="claude:search" content="A line-by-line audit that checks every written statement of intent for a game-market project against the live system. Each row quotes the statement and its sources, says what is true today, and gives a verdict of met, partly, not yet or unknown, with evidence. Filter by verdict, theme and source. A scorecard or compliance checklist.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
/* VOICE work: an audit report Ryan reads to judge whether the project is on track
   IDEA an auditor's findings register: tally first, then every line with its evidence
   PICTURE verdict tally per theme as stacked horizontal bars, with the four totals beside the finding
   COLOUR white, ink #101418, warm yellow slab behind the key figure, slate; red only for not yet
   TYPE Manrope 800 display + Manrope text
   LAYOUT laptop: finding and totals left, tally right; then filters and the register. phone: stacked */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#101418);--ink:light-dark(#101418,#eef1f4);--dim:light-dark(#4a5560,#a9b4bf);--line:light-dark(#dde2e7,#2a323b);--card:light-dark(#f6f8fa,#161c23);--yel:#ffd84a;--met:light-dark(#2f4858,#8fb3c9);--part:light-dark(#c99a00,#ffd84a);--not:light-dark(#c4372c,#ff7a6e);--unk:light-dark(#8a96a3,#6d7884)}}
:root[data-theme=light]{{color-scheme:light}}
:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:16px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Manrope,system-ui,sans-serif;overflow-x:clip}}
.band{{padding:clamp(24px,4vw,56px) max(5vw,16px)}}
.wrap{{max-width:1240px;margin:0 auto}}
.top{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(20px,4vw,56px);align-items:start}}
h1{{font-size:clamp(30px,4.2vw,48px);line-height:1.05;letter-spacing:-.02em;margin:0 0 12px;font-weight:800;text-wrap:balance}}
.lede{{color:var(--dim);margin:0 0 20px;max-width:60ch}}
.figs{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}}
.fig-n{{padding:12px 12px 10px;border-radius:6px;background:var(--card)}}
.fig-n b{{display:block;font-size:clamp(28px,3.4vw,40px);line-height:1;font-weight:800;font-variant-numeric:tabular-nums}}
.fig-n span{{font-size:14px;color:var(--dim)}}
.fig-n.f-met{{background:var(--yel);color:#101418}}.fig-n.f-met span{{color:#3a3320}}
.fig-n.f-notyet b{{color:var(--not)}}
.tally h2,.gaps h2{{font-size:18px;margin:0 0 12px}}
.tr{{display:grid;grid-template-columns:8.5em minmax(0,1fr) 2.2em;gap:10px;align-items:center;margin:6px 0}}
.tl{{font-size:14px;font-weight:600}}.tn{{font-size:14px;color:var(--dim);text-align:right;font-variant-numeric:tabular-nums}}
.bar{{display:flex;height:26px;border-radius:4px;overflow:hidden;background:var(--card)}}
.s{{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:13px;font-weight:700;color:#fff}}
.s.v-met{{background:var(--met);color:var(--bg)}}.s.v-partly{{background:var(--part);color:#101418}}.s.v-notyet{{background:var(--not)}}.s.v-unknown{{background:var(--unk)}}
.key{{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--dim);margin-top:10px}}
.key i{{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}}
.gaps{{margin-top:28px;border-top:1px solid var(--line);padding-top:20px}}
.gaps ol{{margin:0;padding-left:1.3em;display:grid;gap:6px;max-width:80ch}}
.filters{{display:flex;flex-wrap:wrap;gap:10px;align-items:end;border-top:2px solid var(--ink);padding-top:16px;margin-bottom:12px}}
.filters label{{display:grid;gap:4px;font-size:13px;font-weight:600;color:var(--dim)}}
select{{font:inherit;font-size:16px;min-height:44px;padding:0 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);max-width:100%}}
select:focus-visible,a:focus-visible{{outline:3px solid var(--yel);outline-offset:2px}}
.shown{{margin-left:auto;font-size:14px;color:var(--dim);min-height:44px;display:flex;align-items:center}}
.list{{display:grid;gap:10px}}
.row{{border:1px solid var(--line);border-radius:8px;padding:14px 16px}}
.row:target{{box-shadow:0 0 0 3px var(--yel)}}
.rh{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:6px}}
.v{{font-size:13px;font-weight:700;padding:2px 9px;border-radius:999px;white-space:nowrap}}
.v-met{{background:var(--met);color:var(--bg)}}.v-partly{{background:var(--part);color:#101418}}.v-notyet{{background:var(--not);color:#fff}}.v-unknown{{border:1px solid var(--unk);color:var(--dim)}}
.id{{font-weight:700;font-size:14px;font-variant-numeric:tabular-nums}}.th{{font-size:13px;color:var(--dim)}}
blockquote{{margin:0 0 8px;font-size:17px;font-weight:600;line-height:1.4}}
.today{{margin:0 0 6px}}
.meta{{margin:2px 0;font-size:14px;color:var(--dim);overflow-wrap:anywhere}}.meta b{{color:var(--ink);font-weight:600;margin-right:4px}}
.drift{{margin:6px 0 0;font-size:14px;background:color-mix(in srgb,var(--yel) 28%,transparent);padding:4px 8px;border-radius:4px}}
a{{color:inherit}}
.foot{{color:var(--dim);font-size:14px}}
@media(max-width:760px){{.top{{grid-template-columns:minmax(0,1fr)}}.figs{{grid-template-columns:repeat(2,minmax(0,1fr))}}.tr{{grid-template-columns:7em minmax(0,1fr) 2em}}.shown{{margin-left:0;width:100%}}}}
</style></head><body>
<header class="band"><div class="wrap top">
<div><h1>{head}</h1>
<p class="lede">Every statement of intent from the interview, the SOP, Notion and the project notes, checked against the live system on {snap}. Read-only: nothing was changed while checking.</p>
<div class="figs">{figs}</div></div>
<div class="tally"><h2>Verdicts by theme</h2>{tally}
<div class="key"><span><i class="s v-met"></i>met</span><span><i class="s v-partly"></i>partly</span><span><i class="s v-notyet"></i>not yet</span><span><i class="s v-unknown"></i>UNKNOWN</span></div></div>
</div><div class="wrap">{gaps}</div></header>
<main class="band" style="padding-top:0"><div class="wrap">
<div class="filters">
<label for="fv">Verdict<select id="fv"><option value="">All verdicts</option>{vopt}</select></label>
<label for="ft">Theme<select id="ft"><option value="">All themes</option>{topt}</select></label>
<label for="fs">Source<select id="fs"><option value="">All sources</option>{sopt}</select></label>
<span class="shown" id="shown" aria-live="polite">Showing {n} of {n}</span>
</div>
<div class="list" id="list">{cards}</div>
<p class="foot">Evidence files are in the project repo under audit/snapshot/. Drift marks a place where a summary doc dropped or changed what the original said.</p>
</div></main>
<script>{{
const fv=document.getElementById('fv'),ft=document.getElementById('ft'),fs=document.getElementById('fs'),shown=document.getElementById('shown');
const rows=[...document.querySelectorAll('.row')];
const apply=()=>{{let n=0;for(const r of rows){{const ok=(!fv.value||r.dataset.verdict===fv.value)&&(!ft.value||r.dataset.theme===ft.value)&&(!fs.value||r.dataset.source.split(' ').includes(fs.value));r.hidden=!ok;if(ok)n++;}}shown.textContent='Showing '+n+' of '+rows.length;}};
for(const s of [fv,ft,fs])s.addEventListener('change',apply);
}}</script>
</body></html>
"""


def main(path):
    rows = json.load(open(path, encoding="utf-8"))
    here = os.path.dirname(os.path.abspath(path))
    meta = json.load(open(os.path.join(here, "summary.json"), encoding="utf-8"))
    md = render_markdown(rows, meta["snapshot_time"], meta.get("headline"), meta.get("gaps", ()))
    root = os.path.dirname(here)
    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    os.makedirs(os.path.join(here, "out"), exist_ok=True)
    open(os.path.join(root, "reports", "2026-12-10-intent-audit.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(here, "out", "index.html"), "w", encoding="utf-8").write(
        render_html(rows, meta["snapshot_time"], meta.get("headline"), meta.get("gaps", ())))
    print("wrote reports/2026-12-10-intent-audit.md and audit/out/index.html")


if __name__ == "__main__":
    main(sys.argv[1])
