"""v38: Plays tab sorting. Sort by profit avg, low case, return, cash needed or loss chance, high-first or low-first, inside any
filter (All, Recommend, Gambles, Lucky rolls, Locked). "Best first" keeps the old grouped order. Plays with no value for the
chosen number (UNKNOWN) always go last, whichever direction. The choice is remembered on the device (localStorage).

Input : site/worker/index.js as committed for v37 (sha256 fa6f6f15..., live code since version 54262161).
Output: site/worker/index.js (v38), site/worker/patch_v38.flat.json. Page-only change; the server code is untouched.
Run   : python3 -I site/patch_v38.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "fa6f6f15ef4611091fb29eb9462fb3ac2915512407b6748aaa498b8e8322684a"
src = subprocess.run(["git", "-C", str(ROOT), "show", "90c0417:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v37 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


sub("let ply=null,pf='all',ps='low';",
    "let ply=null,pf='all',ps=(()=>{try{return localStorage.getItem('ps')||'best'}catch(e){return 'best'}})(),pd=(()=>{try{return localStorage.getItem('pd')||'desc'}catch(e){return 'desc'}})();")

sub(""" const key={low:p=>p.ev_low??-1e12,ev:p=>p.ev??p.ev_low??-1e12,ret:p=>p.ret??-1,cash:p=>-(p.cash??p.max_buy??1e12)}[ps];
 const grp=p=>p.kind==='locked'?3:p.label==='GAMBLE'?2:p.kind==='lucky'?1:0;
 pick.sort((a,b)=>grp(a)-grp(b)||key(b)-key(a));""",
    """ const grp=p=>p.kind==='locked'?3:p.label==='GAMBLE'?2:p.kind==='lucky'?1:0;
 const fld={ev:p=>p.ev,low:p=>p.ev_low,ret:p=>p.ret,cash:p=>p.cash,loss:p=>p.p_loss}[ps],num=v=>typeof v==='number'&&isFinite(v);
 if(!fld)pick.sort((a,b)=>grp(a)-grp(b)||(b.ev_low??-1e12)-(a.ev_low??-1e12));
 else pick.sort((a,b)=>{const x=fld(a),y=fld(b);if(!num(x)||!num(y))return num(x)?-1:num(y)?1:grp(a)-grp(b);return pd==='asc'?x-y:y-x});
 const unk=fld?pick.filter(p=>!num(fld(p))).length:0;""")

sub("""<select id="psort" aria-label="Sort plays"><option value="low">Sort: low-case profit</option><option value="ev">Sort: average profit</option><option value="ret">Sort: return %</option><option value="cash">Sort: least cash</option></select></div>""",
    """</div>
 <div class="psortrow"><select id="psort" aria-label="Sort plays by"><option value="best">Sort: best first</option><option value="ev">Sort: profit avg</option><option value="low">Sort: low case</option><option value="ret">Sort: return</option><option value="cash">Sort: cash needed</option><option value="loss">Sort: loss chance</option></select>
 ${fld?`<button id="pdir" aria-label="Sort direction">${pd==='asc'?'↑ Low to high':'↓ High to low'}</button>`:''}</div>
 ${unk?`<div class="note">${unk} play${unk>1?'s':''} with this number UNKNOWN ${unk>1?'are':'is'} at the bottom.</div>`:''}""")

sub("""document.addEventListener('change',e=>{if(e.target&&e.target.id==='psort'){ps=e.target.value;renderPlays()}});""",
    """document.addEventListener('change',e=>{if(e.target&&e.target.id==='psort'){ps=e.target.value;pd=ps==='cash'||ps==='loss'?'asc':'desc';try{localStorage.setItem('ps',ps);localStorage.setItem('pd',pd)}catch(x){}renderPlays()}});
document.addEventListener('click',e=>{if(e.target&&e.target.id==='pdir'){pd=pd==='asc'?'desc':'asc';try{localStorage.setItem('pd',pd)}catch(x){}renderPlays()}});""")

sub(".pchips button.cur{background:#2a6fdb;border-color:#2a6fdb;color:#fff}",
    ".pchips button.cur{background:#2a6fdb;border-color:#2a6fdb;color:#fff}"
    ".psortrow{display:flex;gap:8px;margin:0 0 8px}.psortrow select,.psortrow button{min-height:40px;font-size:14px;background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:10px;padding:0 10px}.psortrow select{flex:1;min-width:0}.psortrow button{white-space:nowrap}")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v38.flat.json").write_text(json.dumps({"sha": sha, "base": EXPECT, "r": FLAT}))
print("wrote", OUT, len(s), "chars, sha256", sha)
