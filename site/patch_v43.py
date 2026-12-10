"""v43: change a ledger row's status from the row itself. Tap a row on the Ledger tab: under its details is "Change status" with
four big buttons, Held / Listed / Used up / Sold... The current one is highlighted. Held, Listed and Used up queue the change at once
(same manual-entry pipeline and 90 s Undo bar as "+ Log"); Sold... opens the Sell form with that row and its quantity already
picked, because a sale needs its price. The row shows "-> Listed queued" until the ledger syncs. Sold rows can't be changed.
"Status" is removed from the "+ Log" entry types (the row buttons replace it); the server side (kind 'status') is unchanged.

Input : site/worker/index.js as committed for v42 (sha256 d01eb6c1..., commit bbab73c).
Output: site/worker/index.js (v43), site/worker/patch_v43.flat.json. Page-only change.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "d01eb6c145e3f5b146cf59afd33db36aa246ada571ef7adc50c757ebd8df9b78"
src = subprocess.run(["git", "-C", str(ROOT), "show", "bbab73c:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v42 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


# status control under each row's details
sub("""   </dl>${x.note?`<div class="ldx-note">${esc(x.note)}</div>`:''}`};""",
    """   </dl>${x.note?`<div class="ldx-note">${esc(x.note)}</div>`:''}${stCtl(x)}`};""")
sub("<span>Tap a row for details.</span>", "<span>Tap a row for details or to change its status.</span>")

JS = r"""
// ---- v43: change status from the ledger row (Held / Listed / Used up queue a 'status' entry; Sold... opens Sell)
const stPend={};
function stCtl(x){if(x.status==='sold')return `<div class="stc"><div class="stl">Sold. A sold row can't be changed here: log a correcting entry or tell Claude.</div></div>`;
 const cur=rowSt(x),p=stPend[x.line],pm=p&&!(mine||[]).some(m=>m.id===p.id&&(m.state==='cancelled'||m.state==='rejected'||m.state==='failed'))&&p.s!==cur?p:null;
 return `<div class="stc" data-stline="${x.line}"><div class="stl">Change status${pm?` <span class="amb">→ ${MSTL[pm.s]} queued (Undo in the bar below)</span>`:''}</div>
 <div class="stb">${['OPEN','LISTED','CONSUMED'].map(v=>`<button type="button" data-st="${v}" class="${v===cur?'cur':''}" aria-pressed="${v===cur}"${v===cur?' disabled':''}>${MSTL[v]}</button>`).join('')}<button type="button" data-st="SELL">Sold…</button></div>
 <div class="stro">Unlock with your PIN to change the status.</div><div class="stm" role="status"></div></div>`}
document.addEventListener('click',async e=>{const b=e.target.closest&&e.target.closest('.stc [data-st]');if(!b||b.disabled)return;e.preventDefault();e.stopPropagation();
 const box=b.closest('.stc'),line=+box.dataset.stline,msg=box.querySelector('.stm'),x=mrows().find(r=>r.line===line);if(!x)return;
 if(b.dataset.st==='SELL'){openSheet('sell');mf.line=line;mf.qty=x.qty;renderSheet();return}
 box.querySelectorAll('button').forEach(z=>z.disabled=true);msg.className='stm';msg.textContent='Saving…';
 const body={client_id:(crypto.randomUUID?crypto.randomUUID():Date.now().toString(36)+Math.random().toString(36).slice(2)).replace(/[^A-Za-z0-9_-]/g,''),kind:'status',item:x.item,ledger_line:line,status:b.dataset.st,note:null,entry_time:null};
 try{const r=await fetch('api/manual',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});const d=await r.json().catch(()=>({}));
  if(r.status===401){msg.className='stm bad';msg.innerHTML='Unlock with your PIN first: <a href="/login">Unlock</a>';renderLedgerSoon(box);return}
  if(!r.ok){msg.className='stm bad';msg.textContent='Not changed: '+(d.error||r.status);renderLedgerSoon(box);return}
  stPend[line]={s:body.status,id:d.id};snack(d.entry,d.now);loadMine();renderLedger()}
 catch(_){msg.className='stm bad';msg.textContent='Offline, not changed. Try again.';renderLedgerSoon(box)}});
function renderLedgerSoon(box){box.querySelectorAll('button').forEach(z=>{z.disabled=z.classList.contains('cur')})}
"""
sub("$('#logfab').addEventListener('click',()=>openSheet());", JS + "$('#logfab').addEventListener('click',()=>openSheet());")

# Status is no longer a "+ Log" entry type (kept in KL for the undo bar / My entries text)
sub("function renderSheet(){$('#mkinds').innerHTML=Object.keys(KL).map(",
    "function renderSheet(){if(mk==='status')mfReset('buy');$('#mkinds').innerHTML=Object.keys(KL).filter(k=>k!=='status').map(")

sub(".holdbar a.hbl{",
    ".stc{margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}.stl{font-size:13px;color:var(--dim);margin-bottom:8px}"
    ".stb{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.stb button{min-height:46px;font-size:15px;font-weight:650;background:#0e1216;border:2px solid var(--line);color:var(--txt);border-radius:10px;padding:0 4px}"
    ".stb button.cur{background:#2a6fdb;border-color:#2a6fdb;color:#fff;cursor:default}.stb button:disabled:not(.cur){opacity:.5}"
    ".stm{font-size:13px;color:var(--dim);margin-top:6px}.stm.bad{color:#ff9c98}.stro{display:none;font-size:13px;color:var(--dim)}"
    "body.ro .stb{display:none}body.ro .stro{display:block}"
    ".holdbar a.hbl{")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v43.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v43 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
