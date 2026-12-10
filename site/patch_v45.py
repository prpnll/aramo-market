"""v45: bug fixes from the Dec 10 site review.
Alerts tab
  - Alerts with no post-patch resale were counted and flagged as "leave no profit" (all 54, red). They are now UNKNOWN:
    their own count, grey "UNKNOWN" instead of red "no profit number", and not in the loss banner.
  - "Profit check" showed a raw Unix number (1796925912); now a time + age. Its label said "live resale (shop_guard)", an old-box
    source; now the server's own source text. "site switch n/a" is dropped (the server never sends it).
  - Sort "profit % (lowest first)" put the UNKNOWNs first; they now go last.
Ledger tab
  - A row's detail said "Profit (after 3% fee)" even for a 5% trade-window sale; it now uses the row's own fee (server v45).
  - "This item, all rows" counted the listed/held halves of one ledger line as two rows.
  - A status you set by hand now says so in the row's Status line ("set by you <time>").

Input : site/worker/index.js as committed for v44 (commit cbe3f02). Output: v45 + patch_v45.flat.json. Page-only change.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "d76f5eeac210e896b424a0e32cd767133d387e5e168a617a9eae7aeb14e9490e"
src = subprocess.run(["git", "-C", str(ROOT), "show", "cbe3f02:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v44 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


# ---- Alerts
sub("const bad=A.filter(a=>a.profit===null||a.profit===undefined||a.profit<=0),thin=A.filter(a=>!bad.includes(a)&&a.pct<3);",
    "const unk=A.filter(a=>a.profit===null||a.profit===undefined),bad=A.filter(a=>!unk.includes(a)&&a.profit<=0),thin=A.filter(a=>!unk.includes(a)&&!bad.includes(a)&&a.pct<3);\n"
    " const chk=typeof alr.check_at==='number'?`${new Date(alr.check_at*1000).toLocaleString([],{hour:'2-digit',minute:'2-digit',day:'numeric',month:'short'})} (${ago(alr.check_at)})`:(alr.check_at||'n/a');")
sub("""<div class="s">${op.active||0} active on mesos.watch · site switch ${esc(op.site_switch||'n/a')}</div></div>""",
    """<div class="s">${op.active||0} active on mesos.watch</div></div>""")
sub("""<div class="sumc"><div class="k">Caps leaving no profit</div><div class="v ${bad.length?'neg':'pos'}">${bad.length}</div><div class="s">${thin.length} below the 3% margin</div></div>""",
    """<div class="sumc"><div class="k">Caps leaving no profit</div><div class="v ${bad.length?'neg':'pos'}">${bad.length}</div><div class="s">${thin.length} below the 3% margin${unk.length?` · ${unk.length} UNKNOWN (no post-patch resale yet)`:''}</div></div>""")
sub("""<div class="sumc"><div class="k">Profit check</div><div class="v" style="font-size:17px">${esc(alr.check_at||'n/a')}</div><div class="s">live resale (shop_guard) · synced ${syncAgo(alr.synced_at)}</div></div>`;""",
    """<div class="sumc"><div class="k">Profit check</div><div class="v" style="font-size:17px">${esc(chk)}</div><div class="s">${esc(alr.check_source||'resale from post-patch sales')} · synced ${syncAgo(alr.synced_at)}</div></div>`;""")
sub("""<b>${a.profit===null||a.profit===undefined?'no number':sgn(a.profit)}</b>""", """<b>${sgn(a.profit)}</b>""")
sub("""asort==='pct'?(a.pct===null||a.pct===undefined?-1e9:a.pct)""", """asort==='pct'?(a.pct===null||a.pct===undefined?1e9:a.pct)""")
sub("""const pr=a.profit===null||a.profit===undefined?'<b class="neg">no profit number</b>'""",
    """const pr=a.profit===null||a.profit===undefined?'<b style="color:var(--dim)" title="No post-patch resale price yet (fewer than 3 sales since the patch, or an equipment alert)">UNKNOWN</b>'""")
sub("""Profit = after-fee resale − cap (3% fee), from the profit check at ${esc(alr.check_at||'n/a')}.""",
    """Profit = after-fee resale − cap (3% fee), from the profit check at ${esc(chk)}. UNKNOWN = no post-patch resale yet.""")

# ---- Ledger
sub("""${cell('Profit (after 3% fee)',hasP?""", """${cell(`Profit (after ${x.fee_pct||3}% fee)`,hasP?""")
sub("""const stSub=x.sell_kind==='shop'&&x.status==='listed'?""",
    """const stMan=x.manual_status_at?` · set by you ${hm(x.manual_status_at)}`:'';const stSub=stMan+(x.sell_kind==='shop'&&x.status==='listed'?""")
sub("""x.not_in_shop?' · ledger: listed, not in shop scan':'';""", """x.not_in_shop?' · ledger: listed, not in shop scan':'');""")
sub("""const parts=[`<b>${sq.length}</b> sold of <b>${rs.length}</b> row${rs.length===1?'':'s'}`];""",
    """const nl=new Set(rs.map(r=>r.line)).size,ns=new Set(sq.map(r=>r.line)).size;const parts=[`<b>${ns}</b> sold of <b>${nl}</b> row${nl===1?'':'s'}`];""")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v45.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v45 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
