"""v41: Ledger "+ Log": item search on Buy, a Status entry, and a Reset fields button. The ledger stays automatic (taps, shop
scans, server sync); these are Ryan's manual entries on top, with the same 90 s undo window.

- Buy -> Item: suggestions as you type (items already in your ledger first, then every item name mesos.watch knows). Picking one
  shows when you last bought it and at what price, and the pre-patch usual price; the price field gets that as a hint only.
- Status (new entry type): pick a ledger row, set Held / Listed / Used up. Sold rows are refused (a sale needs its price: use Sell).
  Written by the server's bridge -> ledger.set_status (only the status column changes).
- Reset fields: clears the open form.
Data: site/data/items.json (1,823 names), pushed with POST /box/itemlist (box password), served at GET /api/itemlist.

Input : site/worker/index.js as committed for v40 (sha256 9d058548..., commit 0ba82b3).
Output: site/worker/index.js (v41), site/worker/patch_v41.flat.json.
Run   : python3 -I site/patch_v41.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "9d0585485f524898eed292eb7ad997fcc402ff1583db7a19aef96765ab42bd6f"
src = subprocess.run(["git", "-C", str(ROOT), "show", "0ba82b3:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v40 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def raw(o, n):
    global s
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


def sub(old, new):
    raw(enc(old), enc(new))


# ---------- server ----------
raw("MANUAL_KINDS = ['buy', 'sell', 'list_price', 'note', 'cash'];", "MANUAL_KINDS = ['buy', 'sell', 'list_price', 'note', 'cash', 'status'];")
raw("if (['sell', 'list_price', 'note'].includes(e.kind))", "if (['sell', 'list_price', 'note', 'status'].includes(e.kind))")
raw("if (e.kind === 'note' && !e.note) return { err: 'note required' };",
    "if (e.kind === 'note' && !e.note) return { err: 'note required' };\n"
    "  if (e.kind === 'status') { if (!['OPEN', 'LISTED', 'CONSUMED'].includes(b.status)) return { err: 'status must be OPEN, LISTED or CONSUMED' }; e.status = b.status; }   // v41")
raw("'/api/scroll/close', '/api/hold', '/api/equip'];", "'/api/scroll/close', '/api/hold', '/api/equip', '/api/itemlist'];")
raw("      if (req.method === 'GET' && sub === '/api/equip') {",
    "      if (req.method === 'GET' && sub === '/api/itemlist') {   // v41: every item name, for the + Log Buy suggestions\n"
    "        const r = await env.DB.prepare('SELECT v FROM kv WHERE k = ?').bind('itemlist').first();\n"
    "        if (!r) return J({ error: 'no item list yet' }, 404);\n"
    "        return new Response(r.v, { headers: { 'content-type': 'application/json', 'cache-control': 'private, max-age=86400', 'x-robots-tag': 'noindex, nofollow' } });\n"
    "      }\n"
    "      if (req.method === 'GET' && sub === '/api/equip') {")
raw("      if (req.method === 'POST' && p === '/box/equip') {",
    "      if (req.method === 'POST' && p === '/box/itemlist') {   // v41: box password only\n"
    "        if (!eq(ah, env.BOX_HASH)) return NF();\n"
    "        const t = await req.text(); if (t.length > 1500000) return J({ error: 'too big' }, 413);\n"
    "        let b; try { b = JSON.parse(t); } catch { return J({ error: 'bad json' }, 400); }\n"
    "        if (!b || !Array.isArray(b.items) || !b.items.length || b.items.length > 10000 || !b.items.every(x => x && typeof x.n === 'string' && x.n.length <= 120)) return J({ error: 'bad shape' }, 400);\n"
    "        await kvSet(env, 'itemlist', { at: now(), src: String(b.src || '').slice(0, 200), items: b.items });\n"
    "        return J({ ok: true, items: b.items.length });\n"
    "      }\n"
    "      if (req.method === 'POST' && p === '/box/equip') {")

# ---------- page: kinds, rows, status ----------
sub("const KL={buy:'Buy',sell:'Sell',list_price:'List price',note:'Note',cash:'Cash'};",
    "const KL={buy:'Buy',sell:'Sell',list_price:'List price',note:'Note',cash:'Cash',status:'Status'};\n"
    "const MSTL={OPEN:'Held',LISTED:'Listed',CONSUMED:'Used up'},rowSt=x=>x.status==='listed'?'LISTED':x.status==='consumed'?'CONSUMED':'OPEN';")
sub("function rowOpts(open){const q=(mf.q||'').toLowerCase(),R=mrows().filter(x=>(!open||x.status==='held'||x.status==='listed')&&",
    "function rowOpts(open){const q=(mf.q||'').toLowerCase(),sts=open==='status'?['held','listed','consumed']:open?['held','listed']:null,R=mrows().filter(x=>(!sts||sts.includes(x.status))&&")
sub(" if(k==='note')h=pick(false);",
    """ if(k==='note')h=pick(false);
 if(k==='status'){h=pick('status');if(row){const cur=rowSt(row);if(mf.nstLine!==row.line){mf.nst=cur;mf.nstLine=row.line}
  h+=`<label class="mt">Now: <b>${MSTL[cur]}</b>${row.not_in_shop?' (not seen in your shop)':''}. Change to</label>${seg('nst',[['OPEN','Held'],['LISTED','Listed'],['CONSUMED','Used up']])}`}
  h+=`<div class="note mt">Sold it? Use <button type="button" class="linkb" data-mk="sell">Sell</button> instead; a sale needs its price. Sold rows can't be changed here.</div>`}""")
sub(" if(mk==='cash'){e.amount=parseM(mf.amount);",
    """ if(mk==='status'){if(row){const cur=rowSt(row);Object.assign(e,{item:row.item,ledger_line:row.line,status:mf.nst});ok=!!mf.nst&&mf.nst!==cur;txt=ok?`Set ${row.item} (line ${row.line}) to ${MSTL[mf.nst]}`:'Pick the new status'}else txt='Pick a row'}
 if(mk==='cash'){e.amount=parseM(mf.amount);""")
sub(":x.kind==='note'?`Note on ${x.item}: ${x.note}`:`Cash ${fmt(x.amount)}`}",
    ":x.kind==='note'?`Note on ${x.item}: ${x.note}`:x.kind==='status'?`Status of ${x.item} → ${MSTL[x.status]||x.status}`:`Cash ${fmt(x.amount)}`}")
sub("const s=$('#mrow');s.innerHTML=rowOpts(mk!=='note');return}",
    "const s=$('#mrow');s.innerHTML=rowOpts(mk==='status'?'status':mk!=='note');return}")

# ---------- page: Buy item search ----------
sub("""<input id="mitem" list="mitems" autocomplete="off" value="${esc(mf.item||'')}"><datalist id="mitems">${items.map(i=>`<option value="${esc(i)}">`).join('')}</datalist>""",
    """<div class="sjwrap"><input id="mitem" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="Start typing an item name" role="combobox" aria-autocomplete="list" aria-controls="msug" aria-expanded="false" value="${esc(mf.item||'')}"><div id="msug" class="sug" role="listbox" hidden></div></div><div id="minfo">${minfoH()}</div>""")
sub("""<input id="mprice" inputmode="decimal" autocomplete="off" value="${esc(mf.price||'')}">
  <label class="mt">Type</label>""",
    """<input id="mprice" inputmode="decimal" autocomplete="off" placeholder="${esc(mf.pick&&mf.pick.n===mf.item&&mf.pick.ph||'')}" value="${esc(mf.price||'')}">
  <label class="mt">Type</label>""")

JS = r"""
// ---- v41: + Log Buy item search, Reset fields
let IL=null,ilLoad=null,mL=[],mI=-1;
function ilGet(){if(!ilLoad)ilLoad=fetch('api/itemlist').then(r=>r.ok?r.json():Promise.reject(r.status)).then(d=>{IL=d.items||[];return IL}).catch(e=>{ilLoad=null;throw e});return ilLoad}
function mFind(q){q=q.trim().toLowerCase().replace(/\s+/g,' ');if(!q)return[];const w=q.split(' '),names=new Map();
 for(const x of mrows()){const k=String(x.item).toLowerCase(),o=names.get(k);if(!o||x.line>o.led.line)names.set(k,{n:x.item,led:x})}
 for(const it of IL||[]){const k=it.n.toLowerCase(),o=names.get(k);if(o)o.it=it;else names.set(k,{n:it.n,it})}
 const r=[];for(const [k,o] of names){if(!w.every(x=>k.includes(x)))continue;r.push([k===q?0:k.startsWith(q)?1:k.split(' ').some(t=>t.startsWith(w[0]))?2:3,o.led?0:1,k.length,o])}
 r.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]||a[3].n.localeCompare(b[3].n));return r.slice(0,8).map(x=>x[3])}
function msugShow(on){const b=$('#msug'),i=$('#mitem');if(!b)return;b.hidden=!on;i.setAttribute('aria-expanded',on?'true':'false');if(!on){mI=-1;i.removeAttribute('aria-activedescendant')}}
function msugRender(){const b=$('#msug'),i=$('#mitem');if(!b)return;const q=i.value;if(!q.trim()){mL=[];msugShow(false);return}
 if(!IL&&!ilLoad)ilGet().then(()=>{if(document.activeElement===$('#mitem'))msugRender()}).catch(()=>{});
 mL=mFind(q);if(mI>=mL.length)mI=mL.length-1;
 b.innerHTML=mL.length?mL.map((o,x)=>`<div class="sgi${x===mI?' on':''}" role="option" id="mg${x}" data-mg="${x}" aria-selected="${x===mI}">${icon(o.n)}<b>${esc(o.n)}</b><span>${o.led?(o.led.buy?'last paid '+k2(o.led.buy):'in your ledger'):o.it&&o.it.m?'usual ~'+k2(o.it.m):''}</span></div>`).join(''):`<div class="sgn">${IL?'No match. You can still type any name.':'Loading items…'}</div>`;
 msugShow(true);if(mI>=0)i.setAttribute('aria-activedescendant','mg'+mI);else i.removeAttribute('aria-activedescendant')}
function minfoH(){const o=mf.pick;if(!o||o.n!==mf.item)return '';const L=o.led,m=o.it&&o.it.m;
 return `<div class="sjinfo">${L?`Last bought ${L.qty} × at <b>${fmt(L.buy)}</b>${L.date?' on '+esc(L.date):''} (line ${L.line}, ${esc(L.status)}).`:'Not in your ledger yet.'}${m?` Usual ~${k2(m)} before the patch.`:''}<div class="note">Type what you actually paid.</div></div>`}
function mPick(o){mRead();mf.item=o.n;const L=o.led,m=o.it&&o.it.m;mf.pick={n:o.n,led:L||null,it:o.it||null,ph:L&&L.buy?'last paid '+k2(L.buy):m?'usual ~'+k2(m):''};msugShow(false);renderSheet();const p=$('#mprice');if(p&&!p.value)p.focus()}
$('#sheet').addEventListener('focusin',e=>{if(e.target&&e.target.id==='mitem')ilGet().catch(()=>{})});
$('#sheet').addEventListener('input',e=>{if(!e.target||e.target.id!=='mitem')return;mf.item=e.target.value;if(mf.pick&&mf.pick.n!==mf.item){const el=$('#minfo');if(el)el.innerHTML=''}mI=-1;msugRender()});
$('#sheet').addEventListener('keydown',e=>{if(!e.target||e.target.id!=='mitem')return;const b=$('#msug');if(!b||b.hidden)return;
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!mL.length)return;mI=e.key==='ArrowDown'?(mI+1)%mL.length:(mI<=0?mL.length-1:mI-1);msugRender()}
 else if(e.key==='Enter'){if(mL.length){e.preventDefault();mPick(mL[mI>=0?mI:0])}}
 else if(e.key==='Escape'){e.stopPropagation();msugShow(false)}});
$('#sheet').addEventListener('pointerdown',e=>{const o=e.target.closest&&e.target.closest('[data-mg]');if(o){e.preventDefault();mPick(mL[+o.dataset.mg])}});
$('#sheet').addEventListener('focusout',e=>{if(e.target&&e.target.id==='mitem')setTimeout(()=>{if(document.activeElement!==$('#mitem'))msugShow(false)},120)});
$('#sheet').addEventListener('click',e=>{if(e.target&&e.target.closest&&e.target.closest('#mreset')){mf={};mfReset(mk);$('#merr').textContent='';renderSheet()}});
"""
sub("$('#logfab').addEventListener('click',()=>openSheet());", JS + "$('#logfab').addEventListener('click',()=>openSheet());")

sub("""<button type="button" id="mgo" disabled>Log</button>""",
    """<button type="button" id="mgo" disabled>Log</button><button type="button" id="mreset">Reset fields</button>""")
sub("#mgo{width:100%;margin-top:14px;background:var(--buyb)}",
    "#mgo{width:100%;margin-top:14px;background:var(--buyb)}"
    "#mreset{width:100%;min-height:44px;margin-top:8px;background:transparent;color:var(--txt);border:1px solid var(--line);border-radius:10px;font-size:15px;font-weight:600}"
    ".linkb{background:none;border:0;padding:0;color:#7db3ff;text-decoration:underline;font:inherit;cursor:pointer}#minfo .sjinfo{margin-top:8px}")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v41.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v41 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
