"""v51 (Ryan, Dec 12 2026: "somewhere I can go to see alert changes that were made and why", and which alerts are for the plays).
  Alerts tab: "Alerts | Changes" at the top. Changes lists every change newest first (limits moved, alerts paused or cleared,
  holds, On/Off), each with its reason, from the server's log (server/ops/alert_changes.py, sent in the alerts sync as
  `changes`). Each alert shows a flip / scroll play badge, and a badge when it catches the exact copy of a current play.
  Page only: no Worker code changed.

Input : site/worker/index.js as committed for v50 (commit 896a52f). Output: v51 + patch_v51.flat.json.
Run   : python3 -I site/patch_v51.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "967defc6ea73a7ed1ce811e2e4d1b0a8e162c16b08645dba69260ac93b97097b"
src = subprocess.run(["git", "-C", str(ROOT), "show", "896a52f:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v50 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]
i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)
assert json.dumps(page) == s[i:end]


def pg(old, new):
    global s
    assert page.count(old) == 1, f"page: found {page.count(old)}: {old[:80]!r}"
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"encoded: found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


pg(".asortw{margin:6px 0 4px}", r""".asortw{margin:6px 0 4px}#tab-alerts [hidden]{display:none!important}
.achd{font-size:13px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em;margin:16px 0 4px}
.ach{border-top:1px solid var(--line);padding:10px 0}.ach .h{display:flex;justify-content:space-between;gap:10px;font-size:15px}.ach .h b{font-weight:700}
.ach .tm{color:var(--dim);font-size:13px;white-space:nowrap}.ach .w{font-size:15px;margin-top:3px;font-variant-numeric:tabular-nums}.ach .y{color:var(--dim);font-size:14px;line-height:1.4;margin-top:3px;overflow-wrap:anywhere}
""")
pg('<div id="asy" role="status"></div>', '<div id="asy" role="status"></div>\n<div class="chips" id="aview" role="group" aria-label="Alerts view"><button data-av="list" class="cur" aria-pressed="true">Alerts</button><button data-av="chg" aria-pressed="false">Changes</button></div>')
pg('<div class="sumrow" id="asum"></div>\n<div id="aflag"></div>\n<div class="chips asortw">', '<div id="achg" hidden></div>\n<div id="alist">\n<div class="sumrow" id="asum"></div>\n<div id="aflag"></div>\n<div class="chips asortw">')
pg('<div class="note" id="afoot"></div>\n</section>', '<div class="note" id="afoot"></div>\n</div>\n</section>')
pg("function renderAlerts(){if(!alr)return;", r"""// v51: the change log. Every field is untrusted text.
let aview='list',achf='all';
const ACK={cap:['Limit','limit'],paused:['Paused','pause'],cleared:['Can send again','pause'],added:['Alert added','limit'],removed:['Alert removed','limit'],hold_on:['All alerts on hold','hold'],hold_off:['Hold lifted','hold'],switch_on:['Alerts turned ON','hold'],switch_off:['Alerts turned OFF','hold']};
function renderChg(){const C=((alr&&alr.changes)||[]).filter(c=>ACK[c.kind]),day0=new Date();day0.setHours(0,0,0,0);
 const n=C.filter(c=>c.t*1000>=day0.getTime()).length,cb=document.querySelector('#aview [data-av="chg"]');cb.textContent='Changes'+(n?` (${n} today)`:'');
 if(aview!=='chg')return;
 const L=C.filter(c=>achf==='all'||ACK[c.kind][1]===achf);let d0=null;
 $('#achg').innerHTML=`<div class="chips" role="group" aria-label="Filter changes">${[['all','All'],['limit','Price limits'],['pause','Paused / cleared'],['hold','Hold and On/Off']].map(([k,t])=>`<button data-af="${k}" class="${achf===k?'cur':''}" aria-pressed="${achf===k}">${t}</button>`).join('')}</div>`
 +(L.map(c=>{const dt=new Date(c.t*1000),d=dt.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'short'}),hd=d!==d0?`<div class="achd">${d}</div>`:'';d0=d;
  const ch=c.kind==='cap'&&c.old&&c.new?`${fmt(c.old)} → <b>${fmt(c.new)}</b> <span class="${c.new<c.old?'amb':'pos'}">(${c.new<c.old?'−':'+'}${Math.abs((c.new-c.old)/c.old*100).toFixed(0)}%)</span>`:c.new?`Limit ${fmt(c.new)}`:c.old?`Limit was ${fmt(c.old)}`:'';
  return hd+`<div class="ach"><div class="h"><span>${c.id?`<b>${esc(c.name||'Alert')}</b> <span class="dim">${esc(c.id)}</span>${c.kind==='cap'?'':' · '+ACK[c.kind][0]}`:`<b>${ACK[c.kind][0]}</b>`}</span><span class="tm">${dt.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'})}</span></div>${ch?`<div class="w">${ch}</div>`:''}<div class="y">${esc(c.why||'No reason recorded.')}</div></div>`}).join('')||'<div class="note">No changes of this kind yet.</div>')
 +'<div class="note">Newest 150 changes, in your local time. A limit change here is already on mesos.watch. Paused alerts stay silent even when the switch is ON.</div>'}
document.getElementById('tab-alerts').addEventListener('click',e=>{const v=e.target.closest('[data-av]'),f=e.target.closest('[data-af]');
 if(v){aview=v.dataset.av;$('#achg').hidden=aview!=='chg';$('#alist').hidden=aview==='chg';document.querySelectorAll('#aview button').forEach(b=>{const c=b.dataset.av===aview;b.classList.toggle('cur',c);b.setAttribute('aria-pressed',c)});renderChg()}
 if(f){achf=f.dataset.af;renderChg()}});
function renderAlerts(){if(!alr)return;renderChg();""")
pg("${a.active?'active':'off'}</span>${planTag}", "${a.active?'active':'off'}</span>${a.track?`<span class=\"badge\">${esc(a.track)}</span>`:''}${a.play?`<span class=\"badge ${a.play.label==='RECOMMEND'?'ok':'warn'}\" title=\"This alert catches the exact starting copy of a current play\">also fits a ${esc(a.play.label)} play: ${esc(a.play.path)}</span>`:''}${planTag}")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    assert t.count(o) == 1, o[:60]
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v51.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v51 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
