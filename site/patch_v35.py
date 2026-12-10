"""v35: Plays and Status tabs.

Input : site/worker/index.js as committed for v34 (sha256 bf8d43ec..., live version 58a48bbc).
Output: site/worker/index.js (v35) and site/worker/patch_v35.spec.json (the exact replacements, for the in-connector deploy).
Server: GET /api/plays, GET /api/status (open reads, like the other tabs); POST /box/plays, /box/status (new FEED_HASH secret or BOX_HASH, size-capped).
        No D1 schema change: both feeds live in kv ('tab_plays', 'tab_status').
Page  : tabs Hits, Plays, Ledger, Shop, Alerts, Status. Nothing else changes.
Run   : python3 -I site/patch_v35.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "bf8d43ec218e51caacd0e3b90a60191ecd6a978acb4611a46f88ebeed5bbac88"
s = subprocess.run(["git", "-C", str(ROOT), "show", "de26341:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(s.encode()).hexdigest() == EXPECT, "source is not the live v34 code"

SPEC = {"page": [], "server": []}
WHERE = "page"


def sub(text, old, new, count=1):
    SPEC[WHERE].append([old, new])
    n = text.count(old)
    assert n == count, f"expected {count} match(es), found {n}: {old[:80]!r}"
    return text.replace(old, new)


# ---------- page ----------
i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)

CSS = r"""
/* v35 Plays + Status */
.tabs{gap:4px}.tabs button{padding:0 2px}
@media(max-width:420px){.tabs button{font-size:14px}}
@media(max-width:350px){.tabs button{font-size:12.5px}}
.vbox{border-radius:14px;padding:12px;margin:12px 0;border:1px solid var(--line);background:var(--card)}
.vbox .vt{font-size:19px;font-weight:750}.vbox .vs{font-size:14px;color:var(--dim);margin-top:4px}
.vbox.ok{border-color:#2f8f5b;background:#12271c}.vbox.ok .vt{color:#6fd28f}
.vbox.warn{border-color:#9a7a20;background:#2a2410}.vbox.warn .vt{color:#f2c75c}
.vbox.bad{border-color:var(--bad);background:#2c1616}.vbox.bad .vt{color:#ff9c98}
.strow{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0}
.strow .dot{width:12px;height:12px;border-radius:50%;margin-top:5px;background:var(--dim)}
.strow .dot.ok{background:#4fd18b}.strow .dot.warn{background:#f2c75c}.strow .dot.bad{background:#ff6b6b}
.strow .st{font-weight:650;font-size:15px}.strow .sd{grid-column:2;font-size:13px;color:var(--dim)}
.stlist{margin:6px 0 0;padding:0;list-style:none}.stlist li{font-size:13px;padding:6px 0;border-top:1px solid var(--line)}.stlist li:first-child{border-top:0}
.stlist .sa{color:var(--dim);margin-right:6px;font-variant-numeric:tabular-nums}.stlist .so{color:var(--dim);font-size:12px}
.pban{background:#2a2410;border:1px solid #9a7a20;color:#f2d98a;border-radius:12px;padding:10px 12px;margin:12px 0;font-size:14px}
.pq{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}
.pq div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 10px}.pq .k{font-size:12px;color:var(--dim)}.pq .v{font-size:16px;font-weight:700}
.pchips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.pchips button{min-height:40px;padding:0 12px;font-size:14px;background:var(--card);border:1px solid var(--line);color:var(--dim);border-radius:99px}
.pchips button.cur{background:#2a6fdb;border-color:#2a6fdb;color:#fff}.pchips select{min-height:40px;font-size:14px;background:var(--card);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:0 8px;margin-left:auto}
.play{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;margin:10px 0}
.play .ph{display:flex;gap:10px;align-items:center}.play .pic{width:44px;height:44px;flex:none;background:#0b0f13;border:1px solid var(--line);border-radius:10px;display:flex;align-items:center;justify-content:center}
.play .pic img{width:36px;height:36px;object-fit:contain;image-rendering:pixelated}.play .pn{font-size:17px;font-weight:650;line-height:1.2}
.lab{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.04em;padding:1px 7px;border-radius:99px;margin-right:4px;vertical-align:2px}
.lab.rec{background:#1f9d55;color:#fff}.lab.gam{background:#f0b44c;color:#2a1d00}.lab.unk{background:#56616d;color:#fff}.lab.old{background:transparent;border:1px solid #9a7a20;color:#f2c75c}.lab.lock{background:#3a4552;color:#cfd8e1}
.play .pdo{font-size:14px;margin:8px 0 4px}.play .pdo b{font-variant-numeric:tabular-nums}
.pnums{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;margin:4px 0}.pnums span{color:var(--dim)}.pnums b{font-variant-numeric:tabular-nums}
.pnums .pos{color:#4fd18b}.pnums .neg{color:#ff6b6b}
.pwhy{font-size:12px;color:var(--dim);margin-top:4px}.psc{font-size:12px;color:var(--dim);margin-top:2px}
"""
A34 = "@media(max-width:359px){.blk2 .v{font-size:40px}.item2 .name{font-size:18px}}\n</style>"
page = sub(page, A34, A34.replace("</style>", CSS + "</style>"))
assert page.count(".vbox{") == 1

page = sub(page, '<button role="tab" data-tab="ledger" id="tabledger" aria-controls="tab-ledger">Ledger</button>',
           '<button role="tab" data-tab="plays" id="tabplays" aria-controls="tab-plays">Plays</button><button role="tab" data-tab="ledger" id="tabledger" aria-controls="tab-ledger">Ledger</button>')
page = sub(page, '<button role="tab" data-tab="alerts" id="tabalerts" aria-controls="tab-alerts">Alerts</button></nav>',
           '<button role="tab" data-tab="alerts" id="tabalerts" aria-controls="tab-alerts">Alerts</button><button role="tab" data-tab="status" id="tabstatus" aria-controls="tab-status">Status</button></nav>')
page = sub(page, '<section id="tab-ledger" role="tabpanel" aria-labelledby="tabledger" hidden>',
           '<section id="tab-plays" role="tabpanel" aria-labelledby="tabplays" hidden><div id="plays"><div class="empty">Loading plays…</div></div></section>\n'
           '<section id="tab-status" role="tabpanel" aria-labelledby="tabstatus" hidden><div id="status"><div class="empty">Loading status…</div></div></section>\n'
           '<section id="tab-ledger" role="tabpanel" aria-labelledby="tabledger" hidden>')

TABS_OLD = "['#ledger','#alerts','#shop']"
page = sub(page, TABS_OLD, "['#ledger','#alerts','#shop','#plays','#status']", count=2)
page = sub(page, " ['hits','ledger','shop','alerts'].forEach(x=>{$('#tab-'+x).hidden=x!==t});",
           " ['hits','plays','ledger','shop','alerts','status'].forEach(x=>{$('#tab-'+x).hidden=x!==t});")
page = sub(page, "if(t==='shop')loadShop();if(t==='alerts')loadAlerts()}",
           "if(t==='shop')loadShop();if(t==='alerts')loadAlerts();if(t==='plays')loadPlays();if(t==='status')loadStatus()}")
page = sub(page, "const T=['hits','ledger','shop','alerts'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%4;else if(e.key==='ArrowLeft')i=(i+3)%4;else if(e.key==='Home')i=0;else if(e.key==='End')i=3;",
           "const T=['hits','plays','ledger','shop','alerts','status'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%6;else if(e.key==='ArrowLeft')i=(i+5)%6;else if(e.key==='Home')i=0;else if(e.key==='End')i=5;")
page = sub(page, "if(tab==='alerts')loadAlerts()},15000);", "if(tab==='alerts')loadAlerts();if(tab==='status')loadStatus()},15000);")

JS = r"""
// ---- v35 Plays: the scroll analysis as a list (GET api/plays, pushed by the server's aramo-feeds job from analysis/build_plays.py).
// Labels follow the SOP: RECOMMEND / GAMBLE, each with its reason. basis 'pre-patch' = history, never shown as a current price.
let ply=null,pf='all',ps='low';
const k2=n=>n===null||n===undefined?'UNKNOWN':Math.abs(n)>=1e6?(n/1e6).toFixed(2).replace(/\.?0+$/,'')+'M':Math.abs(n)>=1e3?Math.round(n/1e3)+'k':String(n);
const sg2=n=>n===null||n===undefined?'UNKNOWN':(n>0?'+':n<0?'−':'')+k2(Math.abs(n));
const pct2=n=>n===null||n===undefined?'UNKNOWN':Math.round(n*100)+'%';
async function loadPlays(){try{const r=await fetch('api/plays',{cache:'no-store'});if(!r.ok)throw r.status;ply=await r.json();skew=ply.now-Math.floor(Date.now()/1000);renderPlays()}
 catch(e){$('#plays').innerHTML='<div class="flagbanner">Could not load plays. Retrying when you come back to this tab.</div>'}}
function picH(id){return `<div class="pic">${id?`<img src="https://mesos.watch/art/icons/${encodeURIComponent(id)}.png" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`:''}</div>`}
function labH(p){const l=p.label==='RECOMMEND'?'<span class="lab rec">RECOMMEND</span>':p.label==='GAMBLE'?'<span class="lab gam">GAMBLE</span>':`<span class="lab unk">${esc(p.label||'UNKNOWN')}</span>`;
 return l+(p.basis==='pre-patch'?'<span class="lab old">PRE-PATCH</span>':'')}
function playH(p){
 if(p.kind==='lucky')return `<div class="play">
  <div class="ph">${picH(p.item_id)}<div><div>${labH(p)}<span class="lab unk">LUCKY ROLL</span></div><div class="pn">${esc(p.item)}</div></div></div>
  <div class="pdo">Buy a clean copy with <b>${esc(p.stat)} ${p.min_roll}+</b> at <b>≤ ${fmt(p.max_buy)}</b>. Don't scroll it: resell as is.</div>
  <div class="pnums"><span>Sells for</span><b>${k2(p.resale)}</b><span>low</span><b>${k2(p.resale_low)}</b><span>profit at max buy (low, after 3%)</span><b class="${p.ev_low>0?'pos':'neg'}">${sg2(p.ev_low)}</b><span>sold</span><b>~${p.per_wk}/wk</b></div>
  <div class="pwhy">Usual roll ${esc(p.stat)} ${p.usual_roll} sells ~${k2(p.usual_price)}. ${esc(p.why)}. mesos.watch alert #${esc(p.alert_id)} (off until you shop; cap reset from post-patch prices first).</div></div>`;
 if(p.kind==='locked')return `<div class="play">
  <div class="ph">${picH(p.item_id)}<div><div>${labH(p)}<span class="lab lock">LOCKED</span></div><div class="pn">${esc(p.title||p.item)}</div></div></div>
  <div class="pnums"><span>Cash needed</span><b>${k2(p.cash)}</b><span>sells</span><b>~${k2(p.resale)}</b><span>profit</span><b class="pos">${sg2(p.ev)}</b><span>low</span><b class="pos">${sg2(p.ev_low)}</b><span>sold</span><b>~${p.per_wk}/wk</b></div>
  <div class="pwhy"><b>Needs:</b> ${esc(p.needs)} ${esc(p.why)}</div></div>`;
 const e=p.end||{},sc=Object.entries(p.scrolls||{}).map(([t,v])=>`${esc(v.name)} ~${k2(v.price)} (${fmt(v.n)} sold)`).join(' · ');
 return `<div class="play">
  <div class="ph">${picH(p.item_id)}<div><div>${labH(p)}</div><div class="pn">${esc(p.item)}</div></div></div>
  <div class="pdo">Buy clean at <b>${esc(p.stat)} ${p.start_roll}</b>${p.usual_roll!==p.start_roll?` (usual ${p.usual_roll})`:''} for ~<b>${k2(p.buy)}</b>${p.max_buy?`, max <b>${k2(p.max_buy)}</b>`:', max UNKNOWN'}. Plan: <b>${esc(p.path)}</b>.</div>
  <div class="pnums"><span>Profit avg</span><b class="${p.ev>0?'pos':'neg'}">${sg2(p.ev)}</b><span>low case</span><b class="${p.ev_low>0?'pos':'neg'}">${sg2(p.ev_low)}</b><span>return</span><b>${pct2(p.ret)}</b><span>cash needed</span><b>${k2(p.cash)}</b><span>loss chance</span><b>${pct2(p.p_loss)}</b>${p.label==='GAMBLE'?`<span>worst</span><b class="neg">${sg2(p.worst)}</b>`:''}</div>
  <div class="pwhy">Evidence: base bought ${fmt(p.buy_n)}× in the window; likely result (${esc(p.stat)} ${e.x??'?'}) sold ~${e.per_wk??'?'}/wk. ${p.check_7d?`Last 7 days: ${esc(p.check_7d.label.replace('CALCULATED*','passes'))}, low case ${sg2(p.check_7d.ev_low)}.`:'Last 7 days: no data.'} ${esc(p.why)}.</div>
  ${sc?`<div class="psc">Scrolls: ${sc}</div>`:''}</div>`}
function renderPlays(){const d=ply&&ply.feed,el=$('#plays');if(!d){el.innerHTML=`<div class="flagbanner">No plays published yet. The server sends them; check the Status tab.</div>`;return}
 const all=[...d.plays||[],...d.lucky||[],...d.locked||[]],rec=all.filter(p=>p.label==='RECOMMEND'&&p.kind==='scroll'),best=rec.slice().sort((a,b)=>(b.ev_low||0)-(a.ev_low||0))[0];
 const pick=all.filter(p=>pf==='all'?true:pf==='rec'?p.label==='RECOMMEND'&&p.kind==='scroll':pf==='gam'?p.label==='GAMBLE':pf==='lucky'?p.kind==='lucky':p.kind==='locked');
 const key={low:p=>p.ev_low??-1e12,ev:p=>p.ev??p.ev_low??-1e12,ret:p=>p.ret??-1,cash:p=>-(p.cash??p.max_buy??1e12)}[ps];
 pick.sort((a,b)=>key(b)-key(a));
 const ch=(v,t)=>`<button data-pf="${v}" class="${pf===v?'cur':''}" aria-pressed="${pf===v}">${t}</button>`;
 el.innerHTML=`${d.basis==='pre-patch'?`<div class="pban"><b>History, not current prices.</b> ${esc(d.note)} Window ${esc((d.window_utc||[]).join(' → '))} UTC. Updated ${ago(ply.received)}.</div>`:`<div class="note">Window ${esc((d.window_utc||[]).join(' → '))} UTC · updated ${ago(ply.received)}</div>`}
 <div class="pq"><div><div class="k">What can I buy?</div><div class="v">${rec.length} plays, ${(d.lucky||[]).length} lucky-roll watches</div></div>
 <div><div class="k">How much can I spend?</div><div class="v">UNKNOWN</div><div class="k">No confirmed cash yet (Bankroll tab is next)</div></div>
 <div><div class="k">Best low-case profit</div><div class="v">${best?esc(best.item)+' '+sg2(best.ev_low):'UNKNOWN'}</div></div>
 <div><div class="k">Fees and odds used</div><div class="v" style="font-size:13px">3% store fee · Lesser 100% · Inter. 60% · Greater 10%</div></div></div>
 <div class="pchips" role="group" aria-label="Filter plays">${ch('all','All')}${ch('rec','Recommend')}${ch('gam','Gambles')}${ch('lucky','Lucky rolls')}${ch('lock','Locked')}
 <select id="psort" aria-label="Sort plays"><option value="low">Sort: low-case profit</option><option value="ev">Sort: average profit</option><option value="ret">Sort: return %</option><option value="cash">Sort: least cash</option></select></div>
 ${pick.map(playH).join('')||'<div class="empty">Nothing in this filter.</div>'}
 <div class="note">RECOMMEND = profit at the low (25th percentile) resale price in both the 14-day and last-7-day windows. GAMBLE = profitable on average but uncertain; the reason is on each card. Max buy = the price where the low case breaks even. Profit is after the 3% store fee.</div>`;
 $('#psort').value=ps}
document.addEventListener('click',e=>{const b=e.target.closest('[data-pf]');if(b){pf=b.dataset.pf;renderPlays()}});
document.addEventListener('change',e=>{if(e.target&&e.target.id==='psort'){ps=e.target.value;renderPlays()}});

// ---- v35 Status: is the data usable? (GET api/status = the server's report + what the site knows itself).
// Listings and sales are judged separately on mesos.watch's own times (seen_at / sold_at). A quiet item doesn't prove an outage.
let sts=null;
async function loadStatus(){try{const r=await fetch('api/status',{cache:'no-store'});if(!r.ok)throw r.status;sts=await r.json();skew=sts.now-Math.floor(Date.now()/1000);renderStatus()}
 catch(e){$('#status').innerHTML='<div class="flagbanner">Could not load status from the site itself. The site may be down or your connection dropped.</div>'}}
function stRow(lv,t,d){return `<div class="strow"><i class="dot ${lv}"></i><div class="st">${t}</div><div class="sd">${d}</div></div>`}
function renderStatus(){const s=sts,r=s.report&&s.report.data,rAge=s.report?s.now-s.report.received:null,el=$('#status'),A=t=>t?ago(t):'never',rows=[];let why=[];
 const repLv=rAge===null?'bad':rAge<600?'ok':rAge<1800?'warn':'bad';
 if(repLv!=='ok')why.push(rAge===null?'the server has never reported':'the server stopped reporting '+dur(rAge)+' ago');
 if(r){const L=r.listings||{},S=r.sales||{},C=r.api||{},R=r.relay||{},la=L.newest_seen_at?s.now-L.newest_seen_at:null,sa=S.newest_sold_at?s.now-S.newest_sold_at:null;
  const post=L.post_patch_rows>0,lLv=la===null?'bad':la<900&&post?'ok':la<3600&&post?'warn':'bad';
  if(!post)why.push('mesos.watch has published no listings since the Dec 9 patch');else if(lLv!=='ok')why.push('newest listing is '+dur(la)+' old');
  rows.push(stRow(lLv,'Listings feed',`Newest listing mesos.watch saw: ${A(L.newest_seen_at)}${post?'':' (before the patch)'}. ${fmt(L.live_rows||0)} listings in our last 30 min of checks, ${fmt(L.post_patch_rows||0)} seen after the patch.`));
  const sLv=sa===null?'bad':S.post_patch_rows>0?(sa<7200?'ok':'warn'):'warn';
  rows.push(stRow(sLv,'Sales feed',`Newest sale: ${A(S.newest_sold_at)}. Sales since the patch: ${fmt(S.post_patch_rows||0)}. A quiet stretch alone doesn't prove the feed is broken.`));
  const cOk=r.collector&&r.collector.service==='active'&&C.last_ok_at&&s.now-C.last_ok_at<900,cLv=cOk?(C.failed_1h>0?'warn':'ok'):'bad';
  if(!cOk)why.push('our collector is not getting answers');
  rows.push(stRow(cLv,'Our collector',`${r.collector?esc(r.collector.service):'?'} · last good call ${A(C.last_ok_at)} · ${fmt(C.calls_1h||0)} calls in the last hour, ${fmt(C.failed_1h||0)} failed · ${C.remaining!=null?fmt(C.remaining)+' of '+fmt(C.limit||18000)+' calls left today':'calls left UNKNOWN'}. Running fine doesn't prove mesos.watch's data is fresh.`));
  const rOk=R.service==='active'&&R.connected_at&&(!R.dropped_at||R.connected_at>=R.dropped_at),rLv=rOk?'ok':'bad';
  if(!rOk)why.push('the Discord relay is not connected');
  rows.push(stRow(rLv,'Discord relay (fast alerts)',`${esc(R.service||'?')} · connected ${A(R.connected_at)}${R.dropped_at?' · last drop '+A(R.dropped_at):''} · last alert forwarded ${A(R.last_forward_at)}.`));
 }else rows.push(stRow('bad','Server report','None received yet.'));
 const sw=s.site&&s.site.switch,on=sw&&sw.state==='on';
 rows.push(stRow(on?'ok':'warn','Phone alerts',`Switch is <b>${on?'ON':'OFF'}</b>${sw&&sw.pressed_at?' since '+A(sw.pressed_at):''} · ${fmt((s.site&&s.site.push_subs)||0)} phone(s) subscribed · newest hit ${A(s.site&&s.site.newest_hit)}.`));
 const t=(s.site&&s.site.tabs)||{},old=x=>!x||s.now-x>1800;
 rows.push(stRow([t.ledger,t.alerts,t.shop].some(old)?'warn':'ok','Ledger, Alerts, Shop tabs',`Ledger synced ${A(t.ledger)} · Alerts ${A(t.alerts)} · Shop ${A(t.shop)}.${[t.ledger,t.alerts,t.shop].some(old)?' Older than 30 min: treat those tabs as out of date.':''}`));
 rows.push(stRow(repLv,'Server report',`Last report ${rAge===null?'never':dur(rAge)+' ago'} (sent every 2 min)${r&&r.disk_free_gb!=null?' · '+r.disk_free_gb+' GB disk free':''}.`));
 const ok=why.length===0,n=(r&&r.notes)||{};
 el.innerHTML=`<div class="vbox ${ok?'ok':repLv==='bad'?'bad':'warn'}"><div class="vt">${ok?'Data is usable for alerts':'Not usable for alerts right now'}</div><div class="vs">${ok?'Fresh post-patch listings, collector and relay all working.':esc(why.join('; '))+'.'} Alerts stay paused while data is stale.</div></div>
 ${rows.join('')}
 <h2>Open problems</h2><ul class="stlist card">${(n.problems||[]).map(p=>`<li>${esc(p.text)}${p.owner?` <span class="so">· ${esc(p.owner)}</span>`:''}</li>`).join('')||'<li>None recorded.</li>'}</ul>
 <h2>Recent changes</h2><ul class="stlist card">${(n.changes||[]).map(c=>`<li><span class="sa">${esc(c.at)}</span>${esc(c.text)}</li>`).join('')||'<li>None recorded.</li>'}</ul>
 <div class="note">Updated ${ago(s.now)} · times are mesos.watch's own where it gives one.</div>`}
"""
anchor = "const day=s=>s?String(s).slice(0,10):'';"
page = sub(page, anchor, JS + anchor)
# Fixes after the first test: summary boxes drew a box inside a box; buyable plays first, the locked glove play last.
page = sub(page, ".pq div{background", ".pq>div{background")
page = sub(page, " pick.sort((a,b)=>key(b)-key(a));", " const grp=p=>p.kind==='locked'?3:p.label==='GAMBLE'?2:p.kind==='lucky'?1:0;\n pick.sort((a,b)=>grp(a)-grp(b)||key(b)-key(a));")
s = s[:i] + json.dumps(page) + s[end:]

# ---------- server ----------
WHERE = "server"
s = sub(s, "'/api/manual/undo', '/api/shop'];", "'/api/manual/undo', '/api/shop', '/api/plays', '/api/status'];")
API = r"""      // v35: Plays and Status tabs (open reads). Feeds are pushed by the server to /box/plays and /box/status.
      if (req.method === 'GET' && sub === '/api/plays') {
        const p = await kvGet(env, 'tab_plays');
        return J({ now: now(), received: p ? p.received : null, feed: p ? p.data : null });
      }
      if (req.method === 'GET' && sub === '/api/status') {
        const st = await kvGet(env, 'tab_status'), sw = await switchState(env);
        const nh = await env.DB.prepare('SELECT MAX(at) AS at FROM hits WHERE fixture=0').first();
        const ps = await env.DB.prepare('SELECT COUNT(*) AS n FROM push_subs').first();
        const tb = (await env.DB.prepare("SELECT k, json_extract(v, '$.synced_at') AS t FROM kv WHERE k IN ('tab_ledger','tab_alerts')").all()).results;
        const sf = await env.DB.prepare('SELECT received FROM shop_feed WHERE id=1').first();
        const tt = Object.fromEntries(tb.map(x => [x.k === 'tab_ledger' ? 'ledger' : 'alerts', x.t]));
        return J({ now: now(), report: st ? { received: st.received, data: st.data } : null,
          site: { switch: { state: sw.state, pressed_at: sw.pressed_at }, newest_hit: nh ? nh.at : null, push_subs: ps ? ps.n : 0,
            tabs: { ledger: tt.ledger ?? null, alerts: tt.alerts ?? null, shop: sf ? sf.received : null } } });
      }
      if (req.method === 'GET' && sub === '/api/shop') {"""
s = sub(s, "      if (req.method === 'GET' && sub === '/api/shop') {", API)
BOX = r"""      // v35: the server's feeds for the Plays and Status tabs. Stored whole in kv; the page treats every field as untrusted text.
      if (req.method === 'POST' && (p === '/box/plays' || p === '/box/status')) {
        const t = await req.text(); if (t.length > (p === '/box/plays' ? 400000 : 60000)) return J({ error: 'too large' }, 413);
        let b; try { b = JSON.parse(t); } catch { return J({ error: 'bad json' }, 400); }
        if (!b || typeof b !== 'object' || Array.isArray(b)) return J({ error: 'bad shape' }, 400);
        if (p === '/box/plays' && !Array.isArray(b.plays)) return J({ error: 'bad shape' }, 400);
        await kvSet(env, p === '/box/plays' ? 'tab_plays' : 'tab_status', { received: now(), data: b });
        return J({ ok: true });
      }
      if (req.method === 'POST' && p === '/box/tabs-sync') {"""
s = sub(s, "      if (req.method === 'POST' && p === '/box/tabs-sync') {", BOX)
# The old box still pushes Ledger/Alerts/Shop with BOX_HASH, so that secret stays. The new server gets its own
# secret (FEED_HASH) that is accepted only for the two v35 feed paths.
s = sub(s, "      if (!auth || !eq(await sha(auth), env.BOX_HASH)) return NF();",
        "      const ah = auth ? await sha(auth) : '', feedOk = !!env.FEED_HASH && eq(ah, env.FEED_HASH) && (p === '/box/plays' || p === '/box/status');\n"
        "      if (!auth || (!eq(ah, env.BOX_HASH) && !feedOk)) return NF();")

OUT.write_text(s, encoding="utf-8")
SPEC["sha"] = hashlib.sha256(s.encode()).hexdigest()
(ROOT / "site/worker/patch_v35.spec.json").write_text(json.dumps(SPEC))
print("wrote", OUT, len(s), "chars, sha256", SPEC["sha"][:16])
