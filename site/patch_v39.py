"""v39: Scroll tab, "Start a scroll job": item-name suggestions and clean-stat defaults.

Typing in the Item box lists matching equipment (up to 8; tap, or arrow keys + Enter). Picking one fills:
  - Stat: the item type's usual scroll stat (weapons/gloves W.ATK, wand/staff M.ATK, shoes Speed, earrings INT, else W.DEF),
    with every clean stat shown as a chip to switch to;
  - Starting roll: that stat's usual clean roll (0 if a clean copy has none), with the clean range shown;
  - Slots: the item's clean upgrade slots;
  - Gain L / I / G: the same per-pass gains the scroll analysis uses (analysis/scroll_plays.py gains()).
"Paid for the item" and "Budget" stay blank; the pre-patch usual price is shown as a hint only.
Data: site/data/equip.json (1,218 equips from equip_rolls + equip_roll_stats), pushed once with POST /box/equip (box password)
and served at GET /api/equip (site login, cached 1 day on the device).

Input : site/worker/index.js as committed for v38 (sha256 a306b3b6..., commit 423ad9e).
Output: site/worker/index.js (v39), site/worker/patch_v39.flat.json ([old, new] pairs on the raw script text).
Run   : python3 -I site/patch_v39.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "a306b3b636087b4c85db80fb52b526a250256c11756e998af32151c13e467727"
src = subprocess.run(["git", "-C", str(ROOT), "show", "423ad9e:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v38 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def raw(o, n):
    global s
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


def sub(old, new):          # page text lives inside a JSON string literal
    raw(enc(old), enc(new))


# ---------- server: route (data is pushed by the server box, not baked into the script) ----------
raw("'/api/scroll/close', '/api/hold'];", "'/api/scroll/close', '/api/hold', '/api/equip'];")
raw("      // v35: Plays and Status tabs (open reads).",
    "      if (req.method === 'GET' && sub === '/api/equip') {   // v39: clean equipment list for the Scroll form; changes rarely, cached on the device\n"
    "        const r = await env.DB.prepare('SELECT v FROM kv WHERE k = ?').bind('equip').first();\n"
    "        if (!r) return J({ error: 'no item list yet' }, 404);\n"
    "        return new Response(r.v, { headers: { 'content-type': 'application/json', 'cache-control': 'private, max-age=86400', 'x-robots-tag': 'noindex, nofollow' } });\n"
    "      }\n"
    "      // v35: Plays and Status tabs (open reads).")
raw("      // v35: the server's feeds for the Plays and Status tabs. Stored whole in kv;",
    "      if (req.method === 'POST' && p === '/box/equip') {   // v39: box password only (not the feed password)\n"
    "        if (!eq(ah, env.BOX_HASH)) return NF();\n"
    "        const t = await req.text(); if (t.length > 1500000) return J({ error: 'too big' }, 413);\n"
    "        let b; try { b = JSON.parse(t); } catch { return J({ error: 'bad json' }, 400); }\n"
    "        if (!b || !Array.isArray(b.items) || !b.items.length || b.items.length > 5000 || !b.items.every(x => x && Number.isInteger(x.id) && typeof x.n === 'string' && typeof x.s === 'string' && x.st && typeof x.st === 'object')) return J({ error: 'bad shape' }, 400);\n"
    "        await kvSet(env, 'equip', { at: now(), src: String(b.src || '').slice(0, 200), items: b.items });\n"
    "        return J({ ok: true, items: b.items.length });\n"
    "      }\n"
    "      // v35: the server's feeds for the Plays and Status tabs. Stored whole in kv;")

# ---------- page: form markup ----------
sub("""<label class="full" for="sjitem">Item</label><input class="full" id="sjitem" autocomplete="off">""",
    """<label class="full" for="sjitem">Item</label><div class="full sjwrap"><input id="sjitem" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="Start typing an item name" role="combobox" aria-autocomplete="list" aria-controls="sjsug" aria-expanded="false"><div id="sjsug" class="sug" role="listbox" hidden></div></div><div class="full" id="sjinfo"></div>""")

# picking a play / "Other item" clears the equipment pick
sub("""if(t.id==='sjplay'){const p=t.value===''||t.value==='other'?null:scrPlays.plays.filter(p=>p.kind==='scroll')[+t.value];const set=(id,v)=>{$(id).value=v??''};""",
    """if(t.id==='sjplay'){const p=t.value===''||t.value==='other'?null:scrPlays.plays.filter(p=>p.kind==='scroll')[+t.value];const set=(id,v)=>{$(id).value=v??''};eqSel=null;$('#sjinfo').innerHTML='';$('#sjbase').placeholder='';""")

# the job keeps the item id when it came from the list
sub("""item_id:p?p.item_id:null,""",
    """item_id:p?p.item_id:(eqSel&&eqSel.n===$('#sjitem').value.trim()?eqSel.id:null),""")

# ---------- page: suggestion + defaults logic ----------
JS = r"""
// ---- v39: item suggestions and clean-stat defaults for "Start a scroll job"
let EQ=null,eqLoad=null,eqSel=null,sugI=-1,sugL=[];
const SN={watk:'W.ATK',matk:'M.ATK',wdef:'W.DEF',mdef:'M.DEF',str:'STR',dex:'DEX',int:'INT',luk:'LUK',acc:'Accuracy',avoid:'Avoid',speed:'Speed',jump:'Jump',hp:'HP',mp:'MP'};
const SK=Object.assign(Object.fromEntries(Object.entries(SN).map(([k,v])=>[v.toLowerCase(),k])),{'w.atk':'watk',attack:'watk',atk:'watk','magic attack':'matk',def:'wdef','w def':'wdef',accuracy:'acc',avoidability:'avoid',evasion:'avoid'});
const WPN=new Set(['1h sword','1h axe','1h blunt','dagger','wand','staff','2h sword','2h axe','2h blunt','spear','polearm','bow','crossbow','claw']);
const SLN={'1h sword':'One-handed sword','1h axe':'One-handed axe','1h blunt':'One-handed blunt','2h sword':'Two-handed sword','2h axe':'Two-handed axe','2h blunt':'Two-handed blunt'};
const slotName=s=>SLN[s]||s.charAt(0).toUpperCase()+s.slice(1);
const eqGain=(s,k)=>k==='hp'||k==='mp'?[10,15,20]:k==='watk'&&WPN.has(s)?[1,2,4]:k==='matk'&&(s==='wand'||s==='staff')?[2,4,8]:k==='wdef'||k==='mdef'||(k==='matk'&&s==='gloves')?[2,4,6]:[1,2,3];
const eqMain=it=>it.s==='wand'||it.s==='staff'?'matk':WPN.has(it.s)||it.s==='gloves'?'watk':it.s==='shoes'?'speed':it.s==='earring'?'int':'wdef';
function eqGet(){if(!eqLoad)eqLoad=fetch('api/equip').then(r=>r.ok?r.json():Promise.reject(r.status)).then(d=>{EQ=d.items||[];return EQ}).catch(e=>{eqLoad=null;throw e});return eqLoad}
function eqFind(q){q=q.trim().toLowerCase().replace(/\s+/g,' ');if(!q||!EQ)return[];const w=q.split(' '),r=[];
 for(const it of EQ){const n=it.n.toLowerCase();if(!w.every(x=>n.includes(x)))continue;r.push([n===q?0:n.startsWith(q)?1:n.split(' ').some(t=>t.startsWith(w[0]))?2:3,n.length,it])}
 r.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2].n.localeCompare(b[2].n));return r.slice(0,8).map(x=>x[2])}
function sugShow(on){const b=$('#sjsug'),i=$('#sjitem');if(!b)return;b.hidden=!on;i.setAttribute('aria-expanded',on?'true':'false');if(!on){sugI=-1;i.removeAttribute('aria-activedescendant')}}
function sugRender(){const b=$('#sjsug'),i=$('#sjitem');if(!b)return;const q=i.value;
 if(!q.trim()){sugL=[];sugShow(false);return}
 if(!EQ){b.innerHTML='<div class="sgn">Loading items…</div>';sugShow(true);eqGet().then(()=>{if(document.activeElement===$('#sjitem'))sugRender()}).catch(()=>{b.innerHTML='<div class="sgn">Item list did not load. Type the name; fill the rest by hand.</div>'});return}
 sugL=eqFind(q);if(sugI>=sugL.length)sugI=sugL.length-1;
 b.innerHTML=sugL.length?sugL.map((it,x)=>`<div class="sgi${x===sugI?' on':''}" role="option" id="sg${x}" data-sg="${x}" aria-selected="${x===sugI}">${icon(it.n)}<b>${esc(it.n)}</b><span>${esc(slotName(it.s))}${it.lv?' · Lv '+it.lv:''}${it.sl!=null?' · '+it.sl+' slots':''}</span></div>`).join(''):'<div class="sgn">No equipment matches. You can still type any name.</div>';
 sugShow(true);if(sugI>=0)i.setAttribute('aria-activedescendant','sg'+sugI);else i.removeAttribute('aria-activedescendant')}
function eqStat(k){const it=eqSel;if(!it)return;const v=it.st[k],g=eqGain(it.s,k);
 $('#sjstat').value=SN[k]||k;$('#sjroll').value=v?v[0]:0;$('#sjg').value=g.join('/');eqInfo(k)}
function eqInfo(k){const it=eqSel,el=$('#sjinfo');if(!el)return;if(!it){el.innerHTML='';return}
 const ks=Object.keys(SN).filter(x=>it.st[x]);if(k&&!ks.includes(k))ks.unshift(k);
 const v=it.st[k];
 el.innerHTML=`<div class="sjinfo"><div>${icon(it.n)}<b>${esc(it.n)}</b> · ${esc(slotName(it.s))}${it.lv?' · Lv '+it.lv:''}${it.sl!=null?' · '+it.sl+' slots':''}${it.m?` · usual ~${k2(it.m)} before the patch`:''}</div>
 <div class="sjc">${ks.map(x=>{const a=it.st[x];return `<button type="button" data-eqstat="${x}" class="${x===k?'cur':''}">${SN[x]} ${a?a[0]:0}${a&&a[1]!==a[2]?` <small>${a[1]}–${a[2]}</small>`:''}</button>`}).join('')}</div>
 <div class="note">Clean stats: usual roll, then the range. Tap a stat to scroll that one. ${v?`Starting roll is the usual clean ${SN[k]} (${v[0]}); change it to what yours really has.`:`A clean copy has no ${SN[k]||k}, so the starting roll is 0.`}</div></div>`}
function eqPick(it){eqSel=it;$('#sjitem').value=it.n;const pl=$('#sjplay');if(pl)pl.value='other';sugShow(false);
 $('#sjslots').value=it.sl??'';$('#sjbase').value='';$('#sjbase').placeholder=it.m?'usual ~'+k2(it.m):'';eqStat(eqMain(it))}
document.addEventListener('focusin',e=>{if(e.target&&e.target.id==='sjitem')eqGet().catch(()=>{})});
document.addEventListener('input',e=>{const t=e.target;if(!t)return;
 if(t.id==='sjitem'){const pl=$('#sjplay');if(pl&&pl.value!==''&&pl.value!=='other')pl.value='other';if(eqSel&&eqSel.n!==t.value.trim()){eqSel=null;eqInfo()}sugI=-1;sugRender()}});
document.addEventListener('keydown',e=>{if(!e.target||e.target.id!=='sjitem')return;const b=$('#sjsug');if(!b||b.hidden){if(e.key==='ArrowDown'){sugRender()}return}
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!sugL.length)return;sugI=e.key==='ArrowDown'?(sugI+1)%sugL.length:(sugI<=0?sugL.length-1:sugI-1);sugRender()}
 else if(e.key==='Enter'){if(sugL.length){e.preventDefault();eqPick(sugL[sugI>=0?sugI:0])}}
 else if(e.key==='Escape'){sugShow(false)}});
document.addEventListener('pointerdown',e=>{const o=e.target.closest&&e.target.closest('[data-sg]');if(o){e.preventDefault();eqPick(sugL[+o.dataset.sg])}});
document.addEventListener('click',e=>{const c=e.target.closest&&e.target.closest('[data-eqstat]');if(c){e.preventDefault();eqStat(c.dataset.eqstat)}});
document.addEventListener('focusout',e=>{if(e.target&&e.target.id==='sjitem')setTimeout(()=>{if(document.activeElement!==$('#sjitem'))sugShow(false)},120)});
document.addEventListener('change',e=>{const t=e.target;if(t&&t.id==='sjstat'&&eqSel){const k=SK[t.value.trim().toLowerCase()];if(k)eqStat(k)}});
"""
sub("""const num=v=>{const n=parseInt(String(v).replace(/[^0-9]/g,''),10);return Number.isFinite(n)?n:null};""",
    """const num=v=>{const n=parseInt(String(v).replace(/[^0-9]/g,''),10);return Number.isFinite(n)?n:null};""" + JS)

# ---------- page: styles ----------
sub(".frm .full{grid-column:1/-1}",
    ".frm .full{grid-column:1/-1}"
    ".sjwrap{position:relative}.sjwrap input{width:100%}"
    ".sug{position:absolute;left:0;right:0;top:100%;z-index:40;margin-top:4px;background:var(--card);border:1px solid var(--line);border-radius:10px;max-height:min(360px,50vh);overflow:auto;box-shadow:0 10px 28px rgba(0,0,0,.5)}"
    ".sgi{display:flex;align-items:center;gap:8px;min-height:48px;padding:6px 12px;cursor:pointer;border-bottom:1px solid var(--line);font-size:16px}.sgi:last-child{border-bottom:0}"
    ".sgi.on,.sgi:hover{background:#2a6fdb40}.sgi b{font-weight:650}.sgi span{margin-left:auto;padding-left:8px;color:var(--dim);font-size:13px;text-align:right;white-space:nowrap}"
    ".sgn{padding:12px;color:var(--dim);font-size:14px}"
    ".sjinfo{background:#0e1216;border:1px solid var(--line);border-radius:10px;padding:10px;font-size:14px}.sjinfo .note{margin-top:6px}"
    ".sjc{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}"
    ".frm .sjc button{min-height:36px;padding:0 10px;font-size:14px;font-weight:600;background:transparent;color:var(--txt);border:1px solid var(--line);border-radius:999px}"
    ".frm .sjc button.cur{background:#2a6fdb;border-color:#2a6fdb;color:#fff}.sjc small{color:inherit;opacity:.7;font-weight:400}")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v39.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v39 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
