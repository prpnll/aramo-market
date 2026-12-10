"""v34: Discord-style hit cards (big CH / FM ROOM, real room map with the seller's dot, bigger item, smaller numbers).

Input : the live site code (handoff/maple/hits-page/worker/index.js, sha256 c0bde143..., identical to live version f906e9c7).
Output: site/worker/index.js. Touches only: the hit card (locHead + top of hitBody + CSS), api/hits (adds `card`),
nothing else. Room maps and item icons load in the browser straight from mesos.watch (it blocks Cloudflare's servers).
Run: python3 -I site/patch_v34.py
"""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "handoff/maple/hits-page/worker/index.js"
OUT = ROOT / "site/worker/index.js"
EXPECT = "c0bde1430e3c92b097405739c725f8c1952d18a6aad7ce6234202a523f75d8d5"

s = SRC.read_text(encoding="utf-8")
assert hashlib.sha256(s.encode()).hexdigest() == EXPECT, "source is not the live v33 code"


SPEC = {"page": [], "server": []}
WHERE = "page"


def sub(text, old, new, count=1):
    SPEC[WHERE].append([old, new])
    n = text.count(old)
    assert n == count, f"expected {count} match(es), found {n}: {old[:80]!r}"
    return text.replace(old, new)


# ---------- page (client) ----------
i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)
assert json.dumps(page) == s[i:end], "PAGE does not round-trip"

CSS = r"""
/* v34 hit cards: Discord layout. Big CH / FM ROOM + real room map first, then a big item row, then small numbers. */
.loc2{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 8px}
.blk2{border-radius:12px;padding:4px 8px 6px;text-align:center}
.blk2 .k{display:block;font-size:12px;font-weight:800;letter-spacing:.06em;opacity:.75}
.blk2 .v{display:block;font-size:50px;line-height:1;font-weight:800;font-variant-numeric:tabular-nums}
.blk2.ch{background:#f5b942;color:#3a2600}.blk2.rm{background:#5fdcb0;color:#06372a}
.rmap{position:relative;width:100%;max-height:230px;border-radius:12px;overflow:hidden;background:#0e1216;margin:0 0 6px}
.rmap img{display:block;width:100%;height:100%}
.rmap .sdot{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:#ff2d2d;border:3px solid #fff;box-shadow:0 0 0 5px rgba(255,45,45,.35)}
.card .map{margin:0 0 6px;width:100%;border-radius:12px}
.who2{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin:0 0 8px}
.who2 .sel{font-size:15px;font-weight:650;overflow-wrap:anywhere}.who2 .stitle{color:var(--dim);font-size:13px;overflow-wrap:anywhere}.who2 .ago{margin-left:auto;font-size:12px}
.item2{display:flex;gap:12px;align-items:center;background:#0e1216;border-radius:12px;padding:8px 10px;margin:0 0 6px}
.iw{position:relative;width:64px;height:64px;flex:none;background:#0b0f13;border:1px solid var(--line);border-radius:12px;display:flex;align-items:center;justify-content:center}
.iic{width:52px;height:52px;object-fit:contain;image-rendering:pixelated}
.qb{position:absolute;right:-8px;bottom:-8px;background:#f2c14e;color:#2a1d00;border-radius:10px;font-size:14px;font-weight:800;padding:0 7px;line-height:22px}
.item2 .in{min-width:0}.item2 .name{font-size:20px;line-height:1.2}
.pl{font-size:13px;color:var(--dim)}.pl b{color:var(--txt);font-variant-numeric:tabular-nums}
.coin{display:inline-block;width:10px;height:10px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ffe58a,#f2c14e 55%,#b8860b);margin-right:3px}
.usual{font-size:12px;color:var(--dim)}.usual.good{color:#4fd18b;font-weight:600}.usual.over{color:#f0b44c}
.stats2{display:flex;flex-wrap:wrap;gap:2px 12px;font-size:12px;margin:0 0 4px}.stats2 span{color:var(--dim);margin-right:3px}.stats2 b{color:#6fb8ff}.stats2 .sl b{color:var(--txt)}
.hprof{font-size:12px;border-left:3px solid var(--line);padding:2px 8px;margin:4px 0;color:var(--txt)}.hprof b{font-size:15px;font-variant-numeric:tabular-nums}.hprof .hps{color:var(--dim)}
.hprof.hp-pos{border-color:#4fd18b}.hprof.hp-pos b{color:#4fd18b}.hprof.hp-amb{border-color:#f0b44c}.hprof.hp-amb b{color:#f0b44c}.hprof.hp-neg{border-color:#ff6b6b}.hprof.hp-neg b{color:#ff6b6b}
.card .cap{font-size:11px}.card .alt{font-size:12px}
@media(max-width:359px){.blk2 .v{font-size:40px}.item2 .name{font-size:18px}}
"""
page = sub(page, "</style>", CSS + "</style>", count=page.count("</style>"))  # first style block is the app's
assert page.count(".loc2{") == 1, "page has more than one <style>; check placement"

OLD_LOC = page[page.index("function locHead(h,n,img){"):page.index("// v32 (M9): undecided hits amber")]
NEW_LOC = r"""const ROOMA=[-478,-586,1018,114],ROOMB=[-688,805,778,1595];
function mapHtml(h,img){const c=h.card,r=+h.room;
 if(c&&Number.isFinite(c.x)&&Number.isFinite(c.y)&&r>=1&&r<=20){const b=(r<=6||(r>=13&&r<=16))?ROOMA:ROOMB,pc=(v,a,z)=>Math.max(2,Math.min(98,(v-a)/(z-a)*100)).toFixed(1);
  return `<div class="rmap" style="aspect-ratio:${b[2]-b[0]}/${b[3]-b[1]}"><img src="https://mesos.watch/art/minimap/room${r}.webp" decoding="async" referrerpolicy="no-referrer" alt="Free Market room ${r} map, ${esc(h.owner||'seller')}'s shop marked"><i class="sdot" style="left:${pc(c.x,b[0],b[2])}%;top:${pc(c.y-24,b[1],b[3])}%"></i></div>`}
 return img?`<div class="map"><img src="${esc(img)}" loading="lazy" decoding="async" referrerpolicy="no-referrer" alt="Map card: ${esc(h.owner||'seller')}'s shop, ${esc(LOC_SR(h))}" onerror="this.parentNode.remove()"></div>`:''}
function locHead(h,n,img){const c=h.card;
 return `<div class="loc2" aria-label="${esc(LOC_SR(h))}"><div class="blk2 ch"><span class="k">CH</span><span class="v">${h.channel??'?'}</span></div><div class="blk2 rm"><span class="k">FM ROOM</span><span class="v">${h.room??'?'}</span></div></div>${mapHtml(h,img)}
 <div class="who2"><span class="sel">${esc(h.owner||'seller n/a')}</span>${c&&c.t?`<span class="stitle">“${esc(c.t)}”</span>`:''}${n>1?`<span class="cnt">${n} hits</span>`:''}<span class="ago${ageCls(h)}">${ago(h.at)}</span></div>`}
const kfmt=n=>n>=1e6?(n/1e6).toFixed(2).replace(/\.?0+$/,'')+'m':n>=1e3?Math.round(n/1e3)+'k':String(n);
const STL={watk:'W.ATK',matk:'M.ATK',str:'STR',dex:'DEX',int:'INT',luk:'LUK',wdef:'W.DEF',mdef:'M.DEF',acc:'Accuracy',avoid:'Avoid',speed:'Speed',jump:'Jump',hp:'HP',mp:'MP',crit_rate:'Crit rate',crit_damage:'Crit dmg'};
function usualHtml(h,p){const u=h.card&&h.card.u;if(!u||!p)return '';const v=(p-u)/u*100;
 return v<=-3?`<div class="usual good">${Math.round(-v)}% under the usual ${kfmt(u)}</div>`:v>=3?`<div class="usual over">${Math.round(v)}% over the usual ${kfmt(u)}</div>`:`<div class="usual">About the usual ${kfmt(u)}</div>`}
function statsHtml(h){const st=h.card&&h.card.s;if(!st||typeof st!=='object')return '';
 const r=Object.entries(st).filter(([k,v])=>k!=='slots'&&v).map(([k,v])=>`<span>${esc(STL[k]||k)}</span><b>+${esc(v)}</b>`);
 if(st.slots!==undefined&&st.slots!==null)r.push(`<span class="sl"><span>Slots</span><b>${esc(st.slots)}</b></span>`);
 return r.length?`<div class="stats2">${r.map(x=>x.startsWith('<span class="sl">')?x:`<span class="hst">${x}</span>`).join('')}</div>`:''}
// Est. profit at this hit's price: the matching alert's resale today (api/alerts), minus the 3% store fee, minus the price.
// The alert a hit belongs to: by alert id, else (push-only hits) by item id plus the alert's stat rules against the listing's stats. No match = no number.
function alertFor(h){if(!alr||!alr.alerts)return null;if(h.alert_id){const a=alr.alerts.find(x=>String(x.id)===String(h.alert_id));if(a)return a}
 const st=(h.card&&h.card.s)||{},ok=a=>!a.rules||Object.entries(a.rules).every(([k,r])=>{const v=st[k]??0;return(r.min==null||v>=r.min)&&(r.max==null||v<=r.max)});
 return alr.alerts.find(a=>String(a.item_id)===String(h.item_id)&&ok(a))||null}
function estHtml(h,p){const a=p?alertFor(h):null;if(!a||a.resale===null||a.resale===undefined)return '';
 const net=Math.floor(a.resale*0.97),e=net-p,pct=e/p*100,c=e<=0?'hp-neg':pct<3?'hp-amb':'hp-pos';
 return `<div class="hprof ${c}"><b>${sgn(e)}</b> <span>(${pct.toFixed(1)}%)</span> <span class="hps">est. profit each · resale today ${fmt(a.resale)} − 3% = ${fmt(net)} · check ${esc(alr.check_at||'n/a')}</span></div>`}
"""
page = sub(page, OLD_LOC, NEW_LOC)

OLD_TOP = """ let body=`<div class="name">${esc(h.name)}${tags}</div>${h.label?`<div class="roll">${esc(h.label)}</div>`:''}
 <div class="price">${fmt(shopP(h)??h.unit_price)} <span class="plabel">${shopP(h)!==null?'shop price':'hit price'}</span></div>"""
NEW_TOP = """ const c=h.card,p=shopP(h)??h.unit_price,q=(c&&c.q)||h.shop_qty||1,sh=statsHtml(h);
 let body=`<div class="item2"><div class="iw">${h.item_id?`<img class="iic" src="https://mesos.watch/art/icons/${encodeURIComponent(h.item_id)}.png" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`:''}${q>1?`<span class="qb" aria-label="${q} in shop">${q}</span>`:''}</div>
 <div class="in"><div class="name">${esc(h.name)}${tags}</div><div class="pl"><span class="coin" aria-hidden="true"></span><b>${fmt(p)}</b> each <span class="plabel">${shopP(h)!==null?'shop price':'hit price'}</span>${q>1?` · ${q} in shop`:''}</div>${usualHtml(h,p)}</div></div>
 ${sh||(h.label?`<div class="roll">${esc(h.label)}</div>`:'')}${estHtml(h,p)}"""
page = sub(page, OLD_TOP, NEW_TOP)
page = sub(page, "${h.alert_label?' '+esc(h.alert_label):''}</div>${pacHtml(h)}`;", "${h.alert_label?' '+esc(h.alert_label):''}</div>`;")
s = s[:i] + json.dumps(page) + s[end:]

# ---------- server ----------
WHERE = "server"
CARD_FN = r"""// v34: mesos.watch's alert card URL (stored by the relay in hits.raw) carries the exact hit as base64 JSON.
// Only these fields leave raw, and only with safe types: x/y (shop position), t (shop title), q (qty), u (usual), l (kind), s (equip stats).
function cardOf(raw) {
  const u = mapImg(raw); if (!u) return null;
  const m = u.match(/\/alert\/card\/([A-Za-z0-9_-]{8,3000})/); if (!m) return null;
  try {
    const b = m[1].replace(/-/g, '+').replace(/_/g, '/'); const d = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(b + '='.repeat((4 - b.length % 4) % 4)), c => c.charCodeAt(0))));
    if (!d || typeof d !== 'object') return null;
    const int = v => Number.isInteger(v) && Math.abs(v) < 1e10 ? v : null, str = (v, n) => typeof v === 'string' && v ? v.slice(0, n) : null;
    let st = null;
    if (d.s && typeof d.s === 'object' && !Array.isArray(d.s)) { st = {}; for (const [k, v] of Object.entries(d.s).slice(0, 24)) if (/^[a-z_]{1,16}$/.test(k) && int(v) !== null) st[k] = v; }
    return { x: int(d.x), y: int(d.y), t: str(d.t, 60), q: int(d.q), u: int(d.u), l: str(d.l, 40), s: st };
  } catch { return null; }
}
"""
s = sub(s, "\n\n// ---- Push ingest:", "\n" + CARD_FN + "\n// ---- Push ingest:")
s = sub(s, "          map_img: mapImg(r.raw),", "          map_img: mapImg(r.raw), card: cardOf(r.raw),")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding="utf-8")
SPEC["sha"] = hashlib.sha256(s.encode()).hexdigest()
(ROOT / "site/worker/patch_v34.spec.json").write_text(json.dumps(SPEC))
print("wrote", OUT, len(s), "chars, sha256", hashlib.sha256(s.encode()).hexdigest()[:16])
