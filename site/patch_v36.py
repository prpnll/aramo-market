"""v36: Bankroll and Scrolling tabs.

Input : site/worker/index.js as committed for v35 (git a9406f6, sha256 20f45c41..., live version ae478fc6).
Output: site/worker/index.js (v36), site/worker/patch_v36.spec.json, site/worker/patch_v36.flat.json.
D1    : two new tables, created before deploy (site/v36_schema.sql): scroll_jobs, scroll_steps. kv 'bankroll' seeded with the
        Dec 9 in-game reconcile (10,488,345) and the provisional 2.5M reserve.
Server: GET /api/bankroll, POST /api/bankroll (cash or reserve, PIN session); GET /api/scroll,
        POST /api/scroll/job | step | void | close (PIN session). Corrections never delete: a step is voided and stays visible.
Page  : tabs Hits, Plays, Scroll, Bank / Ledger, Shop, Alerts, Status (two rows of four on phones). Plays' "How much can I
        spend?" now shows the deployable amount.
Run   : python3 -I site/patch_v36.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "20f45c41bae4df1b6bbe818fb5c9250e2f8c8abc189cb7be35e7beaefa86de19"
s = subprocess.run(["git", "-C", str(ROOT), "show", "a9406f6:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(s.encode()).hexdigest() == EXPECT, "source is not the live v35 code"

SPEC = {"page": [], "server": [], "page2": []}
WHERE = "page"


def sub(text, old, new, count=1):
    SPEC[WHERE].append([old, new])
    n = text.count(old)
    assert n == count, f"expected {count} match(es), found {n}: {old[:80]!r}"
    return text.replace(old, new)


i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)

CSS = r"""
/* v36 Bankroll + Scrolling; eight tabs: two rows of four on phones */
@media(max-width:899px){.tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}.tabs button{min-height:38px}}
@media(min-width:900px){.tabs{max-width:820px}}
.bk{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin:12px 0}
.bk h3{margin:0 0 6px;font-size:13px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em}
.bkrow{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-top:1px solid var(--line);font-size:14px}.bkrow:first-of-type{border-top:0}
.bkrow b{font-variant-numeric:tabular-nums;white-space:nowrap}.bkrow .d{color:var(--dim);font-size:12px}
.bkbig{font-size:30px;font-weight:800;font-variant-numeric:tabular-nums}.bkbig.neg{color:#ff6b6b}
.bar{height:6px;background:#0e1216;border-radius:4px;overflow:hidden;margin-top:4px}.bar i{display:block;height:100%;background:#2a6fdb}
.frm{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}.frm .full{grid-column:1/-1}
.frm input,.frm select{min-height:44px;font-size:17px}.frm select{width:100%;background:#0e1216;color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:0 8px}
.frm button,.sjb button{min-height:44px;font-size:15px;border-radius:10px;border:1px solid var(--line);background:#2a6fdb;color:#fff;font-weight:650}
.frm button.sec,.sjb button.sec{background:transparent;color:var(--txt)}
.frm .msg{grid-column:1/-1;font-size:13px;color:var(--dim)}.frm .msg.bad{color:#ff9c98}.frm .msg.ok{color:#6fd28f}
.sj{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin:12px 0}
.sj .sjh{font-size:18px;font-weight:700}.sj .sjs{font-size:14px;margin:4px 0}.sj .sjs b{font-variant-numeric:tabular-nums}
.steps{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.steps span{font-size:13px;padding:3px 8px;border-radius:8px;background:#0e1216;border:1px solid var(--line);font-variant-numeric:tabular-nums}
.steps .ok{border-color:#2f8f5b;color:#6fd28f}.steps .no{border-color:#8f2f2f;color:#ff9c98}.steps .vd{text-decoration:line-through;opacity:.5}
.sjb{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}.sjb .pass{background:#1f9d55}.sjb .fail{background:#b23b3b}
.hint{background:#2a2410;border:1px solid #9a7a20;color:#f2d98a;border-radius:10px;padding:8px 10px;font-size:13px;margin:8px 0}
"""
A35 = ".pwhy{font-size:12px;color:var(--dim);margin-top:4px}.psc{font-size:12px;color:var(--dim);margin-top:2px}\n</style>"
page = sub(page, A35, A35.replace("</style>", CSS + "</style>"))

page = sub(page, '<button role="tab" data-tab="ledger" id="tabledger" aria-controls="tab-ledger">Ledger</button>',
           '<button role="tab" data-tab="scroll" id="tabscroll" aria-controls="tab-scroll">Scroll</button><button role="tab" data-tab="bank" id="tabbank" aria-controls="tab-bank">Bank</button><button role="tab" data-tab="ledger" id="tabledger" aria-controls="tab-ledger">Ledger</button>')
page = sub(page, '<section id="tab-ledger" role="tabpanel" aria-labelledby="tabledger" hidden>',
           '<section id="tab-scroll" role="tabpanel" aria-labelledby="tabscroll" hidden><div id="scroll"><div class="empty">Loading scroll jobs…</div></div></section>\n'
           '<section id="tab-bank" role="tabpanel" aria-labelledby="tabbank" hidden><div id="bank"><div class="empty">Loading bankroll…</div></div></section>\n'
           '<section id="tab-ledger" role="tabpanel" aria-labelledby="tabledger" hidden>')
page = sub(page, "['#ledger','#alerts','#shop','#plays','#status']", "['#ledger','#alerts','#shop','#plays','#status','#scroll','#bank']", count=2)
page = sub(page, " ['hits','plays','ledger','shop','alerts','status'].forEach(x=>{$('#tab-'+x).hidden=x!==t});",
           " ['hits','plays','scroll','bank','ledger','shop','alerts','status'].forEach(x=>{$('#tab-'+x).hidden=x!==t});")
page = sub(page, "if(t==='plays')loadPlays();if(t==='status')loadStatus()}",
           "if(t==='plays')loadPlays();if(t==='status')loadStatus();if(t==='scroll')loadScroll();if(t==='bank')loadBank()}")
page = sub(page, "const T=['hits','plays','ledger','shop','alerts','status'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%6;else if(e.key==='ArrowLeft')i=(i+5)%6;else if(e.key==='Home')i=0;else if(e.key==='End')i=5;",
           "const T=['hits','plays','scroll','bank','ledger','shop','alerts','status'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%8;else if(e.key==='ArrowLeft')i=(i+7)%8;else if(e.key==='Home')i=0;else if(e.key==='End')i=7;")
page = sub(page, "if(tab==='alerts')loadAlerts();if(tab==='status')loadStatus()},15000);",
           "if(tab==='alerts')loadAlerts();if(tab==='status')loadStatus();if(tab==='bank'&&!bankBusy())loadBank()},15000);")
# Plays: "How much can I spend?" from the bankroll
page = sub(page, "async function loadPlays(){try{const r=await fetch('api/plays',{cache:'no-store'});if(!r.ok)throw r.status;ply=await r.json();",
           "async function loadPlays(){try{const r=await fetch('api/plays',{cache:'no-store'});if(!r.ok)throw r.status;ply=await r.json();await bankData().catch(()=>{});")
page = sub(page, """ <div><div class="k">How much can I spend?</div><div class="v">UNKNOWN</div><div class="k">No confirmed cash yet (Bankroll tab is next)</div></div>""",
           """ <div><div class="k">How much can I spend?</div>${spendH()}</div>""")

JS = r"""
// ---- v36 Bankroll: confirmed cash (when and how it was confirmed) − reserve − money set aside for active scroll jobs.
// Open items are shown at cost as money tied up, never as cash. Edits need the PIN session and are kept as history.
let bnk=null,bled=null;
const bankBusy=()=>{const a=document.activeElement;return !!(a&&a.closest&&a.closest('#bank .frm'))};
async function bankData(){const [a,b]=await Promise.all([fetch('api/bankroll',{cache:'no-store'}),fetch('api/ledger',{cache:'no-store'})]);if(!a.ok)throw a.status;bnk=await a.json();bled=b.ok?await b.json():null;skew=bnk.now-Math.floor(Date.now()/1000)}
function bankMath(){const b=(bnk&&bnk.bank)||{},cash=b.cash?b.cash.v:null,res=b.reserve?b.reserve.v:0,planned=((bnk&&bnk.jobs)||[]).reduce((t,j)=>t+Math.max(0,j.budget-j.base_cost-j.spent),0);
 return {cash,res,planned,dep:cash===null?null:cash-res-planned,cashAt:b.cash?b.cash.at:null}}
function spendH(){const m=bankMath();if(m.dep===null)return '<div class="v">UNKNOWN</div><div class="k">No confirmed cash on the Bank tab</div>';
 const old=m.cashAt&&srvNow()-m.cashAt>86400;return `<div class="v">${k2(m.dep)}</div><div class="k">cash ${k2(m.cash)} − reserve ${k2(m.res)}${m.planned?` − jobs ${k2(m.planned)}`:''}${old?' · cash confirmed '+ago(m.cashAt)+', confirm it in game':''}</div>`}
async function loadBank(){try{await bankData();renderBank()}catch(e){$('#bank').innerHTML='<div class="flagbanner">Could not load the bankroll. Retrying when you come back to this tab.</div>'}}
function renderBank(){const b=bnk.bank||{},m=bankMath(),sum=bled&&bled.summary,rows=(bled&&bled.rows)||[];
 const open=rows.filter(r=>r.tag==='flip'&&(r.status==='held'||r.status==='listed')),g={};for(const r of open){const x=g[r.item]||(g[r.item]={item:r.item,qty:0,cost:0,listed:0});x.qty+=r.qty||0;x.cost+=r.cost||0;if(r.status==='listed')x.listed+=r.qty||0}
 const grp=Object.values(g).sort((a,b)=>b.cost-a.cost),tied=grp.reduce((t,x)=>t+x.cost,0),total=(m.cash||0)+tied;
 const old=m.cashAt&&srvNow()-m.cashAt>86400,est=sum&&sum.cash!=null&&m.cash!==null&&sum.cash!==m.cash;
 const hist=(b.history||[]).slice(0,10);
 $('#bank').innerHTML=`<div class="bk"><h3>Deployable now</h3><div class="bkbig ${m.dep!==null&&m.dep<0?'neg':''}">${m.dep===null?'UNKNOWN':fmt(m.dep)}</div>
 <div class="bkrow"><span>Confirmed cash<div class="d">${b.cash?esc(b.cash.src||'')+(b.cash.at?' · '+new Date(b.cash.at*1000).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+' ('+ago(b.cash.at)+')':''):'none recorded'}</div></span><b>${m.cash===null?'UNKNOWN':fmt(m.cash)}</b></div>
 <div class="bkrow"><span>− Reserve<div class="d">${b.reserve?esc(b.reserve.note||b.reserve.src||''):''} Your call; my recommendation comes with post-patch prices.</div></span><b>${fmt(m.res)}</b></div>
 <div class="bkrow"><span>− Set aside for active scroll jobs<div class="d">budget left on ${(bnk.jobs||[]).length} job(s)</div></span><b>${fmt(m.planned)}</b></div>
 ${old?`<div class="hint">Cash was last confirmed ${ago(m.cashAt)}. Next time you're in game, check your mesos and enter it below.</div>`:''}
 ${est?`<div class="note">The ledger's running total is ${fmt(sum.cash)} (auto-logged sales, not confirmed by you).</div>`:''}</div>
 <div class="bk"><h3>Tied up in items (at cost, not cash)</h3><div class="bkrow"><span>Total</span><b>${fmt(tied)}</b></div>
 ${grp.map(x=>{const sh=total?x.cost/total:0;return `<div class="bkrow"><span>${esc(x.item)} ×${x.qty}${x.listed?` <span class="d">(${x.listed} listed)</span>`:''}<div class="bar"><i style="width:${Math.max(2,Math.round(sh*100))}%"></i></div></span><b>${fmt(x.cost)} <span class="d">${Math.round(sh*100)}%</span></b></div>`}).join('')||'<div class="note">Nothing open.</div>'}
 <div class="note">Share = cost ÷ (confirmed cash + items at cost). No position limit is set; one would need testing first. Ledger synced ${bled&&bled.synced_at?ago(bled.synced_at):'never'}.</div></div>
 <div class="bk"><h3>Update</h3>
 <div class="frm"><label class="full" for="bkcash">Mesos on hand now (check in game)</label><input id="bkcash" inputmode="numeric" placeholder="${m.cash??''}" autocomplete="off"><button data-bk="cash">Confirm cash</button>
 <label class="full" for="bkres">Reserve</label><input id="bkres" inputmode="numeric" placeholder="${m.res}" autocomplete="off"><button data-bk="reserve" class="sec">Set reserve</button><div class="msg" id="bkmsg"></div></div>
 <div class="robox">Read-only. <a href="/login">Unlock with PIN</a> to update.</div></div>
 <div class="bk"><h3>Changes</h3>${hist.map(h=>`<div class="bkrow"><span>${h.field==='cash'?'Cash':'Reserve'} ${h.prev!=null?fmt(h.prev)+' → ':''}${fmt(h.v)}<div class="d">${esc(h.src)}${h.note?' · '+esc(h.note):''}</div></span><span class="d">${ago(h.at)}</span></div>`).join('')||'<div class="note">No changes recorded on the site yet.</div>'}</div>`}
document.addEventListener('click',async e=>{const btn=e.target.closest('[data-bk]');if(!btn)return;const f=btn.dataset.bk,inp=$(f==='cash'?'#bkcash':'#bkres'),msg=$('#bkmsg'),v=parseInt(String(inp.value).replace(/[^0-9]/g,''),10);
 if(!Number.isFinite(v)){msg.className='msg bad';msg.textContent='Enter a number first.';return}
 btn.disabled=true;try{const r=await fetch('api/bankroll',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({field:f,value:v})});
  if(r.status===401){msg.className='msg bad';msg.innerHTML='Unlock with your PIN first: <a href="/login">Unlock</a>';return}
  if(!r.ok)throw r.status;inp.value='';await loadBank();const m2=$('#bkmsg');if(m2){m2.className='msg ok';m2.textContent=(f==='cash'?'Cash':'Reserve')+' saved: '+fmt(v)}}
 catch(x){msg.className='msg bad';msg.textContent='Not saved ('+x+'). Try again.'}finally{btn.disabled=false}});

// ---- v36 Scrolling: one job per item being scrolled. Start from a play (plan, gains and scroll prices filled in) or any item.
// Each scroll is a step: tier, price paid, passed or failed. Undo voids the last step (kept, struck through), never deletes.
let scr=null,scrPlays=null;
const TN={L:'Lesser',I:'Intermediate',G:'Greater'},RATE={L:1,I:0.6,G:0.1};
async function loadScroll(){try{const [a,b]=await Promise.all([fetch('api/scroll',{cache:'no-store'}),fetch('api/plays',{cache:'no-store'})]);if(!a.ok)throw a.status;scr=await a.json();scrPlays=b.ok?(await b.json()).feed:null;skew=scr.now-Math.floor(Date.now()/1000);renderScroll()}
 catch(e){$('#scroll').innerHTML='<div class="flagbanner">Could not load scroll jobs. Retrying when you come back to this tab.</div>'}}
function jobState(j){const st=scr.steps.filter(s=>s.job_id===j.id),live=st.filter(s=>!s.void),g=JSON.parse(j.gains||'{}'),plan=JSON.parse(j.plan||'[]'),sc=JSON.parse(j.scrolls||'{}');
 const roll=j.start_roll+live.reduce((t,s)=>t+(s.ok?(g[s.tier]||0):0),0),spent=live.reduce((t,s)=>t+s.price,0),left=j.slots-live.length,next=plan[live.length]||null;
 return {st,live,g,plan,sc,roll,spent,left,next}}
function jobH(j){const x=jobState(j),act=j.state==='active',iu=x.live.filter(s=>s.tier==='I'),ip=iu.filter(s=>s.ok).length;
 const hint=act&&iu.length>=3&&ip<=1?'<div class="hint">3+ Intermediate scrolls with 0–1 passes: the recovery plan says finish the remaining slots with Lessers instead of chasing.</div>':'';
 const dflt=x.next||'L',pr=t=>x.sc[t]?x.sc[t].price:'';
 return `<div class="sj" data-job="${j.id}"><div class="sjh">${esc(j.item)}</div>
 <div class="sjs">${esc(j.stat)} <b>${j.start_roll}</b> → now <b>${x.roll}</b> · <b>${x.left}</b> of ${j.slots} slots left · spent <b>${k2(j.base_cost+x.spent)}</b>${j.budget?` of ${k2(j.budget)} budget`:''}${act?'':` · <b>${j.state==='done'?'finished':'stopped'}</b> ${ago(j.closed_at)}`}</div>
 ${x.plan.length?`<div class="pwhy">Plan: ${esc(x.plan.map(t=>t).join('-'))}${act&&x.left?` · next by plan: <b>${x.next?TN[x.next]:'stop and sell'}</b>${x.next&&x.sc[x.next]?' ('+esc(x.sc[x.next].name)+' ~'+k2(x.sc[x.next].price)+')':''}`:''}. The plan assumes the likely outcome; after a fail, check the Plays card again.</div>`:''}
 <div class="steps">${x.st.map(s=>`<span class="${s.void?'vd':s.ok?'ok':'no'}" title="${s.void?'undone':''}">${s.tier} ${s.ok?'✓':'✗'} ${k2(s.price)}</span>`).join('')||'<span>No scrolls yet</span>'}</div>${hint}
 ${act?`<div class="frm sjf"><select aria-label="Scroll tier" data-f="tier">${['L','I','G'].map(t=>`<option value="${t}" ${t===dflt?'selected':''} data-p="${pr(t)}">${TN[t]} (${RATE[t]*100}%)</option>`).join('')}</select><input data-f="price" inputmode="numeric" placeholder="price paid" value="${pr(dflt)}" aria-label="Price paid for this scroll">
 </div><div class="sjb"><button class="pass" data-sa="pass" ${x.left?'':'disabled'}>Passed</button><button class="fail" data-sa="fail" ${x.left?'':'disabled'}>Failed</button>
 <button class="sec" data-sa="void" ${x.live.length?'':'disabled'}>Undo last</button><button class="sec" data-sa="${x.left?'stop':'done'}">${x.left?'Stop here':'Finished'}</button></div><div class="msg"></div>`:''}</div>`}
function renderScroll(){const jobs=scr.jobs||[],act=jobs.filter(j=>j.state==='active'),done=jobs.filter(j=>j.state!=='active');
 const all=scr.steps.filter(s=>!s.void),cal=['L','I','G'].map(t=>{const a=all.filter(s=>s.tier===t),p=a.filter(s=>s.ok).length;return a.length?`${TN[t]}: ${p}/${a.length} passed (${Math.round(p/a.length*100)}%, assumed ${RATE[t]*100}%)`:''}).filter(Boolean);
 const opts=((scrPlays&&scrPlays.plays)||[]).filter(p=>p.kind==='scroll').map((p,i)=>`<option value="${i}">${esc(p.label==='GAMBLE'?'GAMBLE · ':'')}${esc(p.item)} · ${esc(p.stat)} ${p.start_roll} · ${esc(p.path)}</option>`).join('');
 $('#scroll').innerHTML=`${act.map(jobH).join('')||'<div class="note">No scroll job in progress.</div>'}
 <div class="bk"><h3>Start a scroll job</h3><div class="frm" id="sjnew"><select class="full" id="sjplay" aria-label="Start from a play"><option value="">Pick a play (fills everything in)…</option>${opts}<option value="other">Other item</option></select>
 <label class="full" for="sjitem">Item</label><input class="full" id="sjitem" autocomplete="off">
 <div><label for="sjstat">Stat</label><input id="sjstat" autocomplete="off" placeholder="W.DEF"></div><div><label for="sjroll">Starting roll</label><input id="sjroll" inputmode="numeric"></div>
 <div><label for="sjslots">Slots</label><input id="sjslots" inputmode="numeric"></div><div><label for="sjbase">Paid for the item</label><input id="sjbase" inputmode="numeric"></div>
 <div><label for="sjbud">Budget (item + scrolls)</label><input id="sjbud" inputmode="numeric"></div><div><label for="sjg">Gain L / I / G</label><input id="sjg" placeholder="1/2/3" autocomplete="off"></div>
 <button class="full" id="sjgo">Start job</button><div class="msg" id="sjmsg"></div></div><div class="robox">Read-only. <a href="/login">Unlock with PIN</a> to record scrolls.</div></div>
 ${cal.length?`<div class="bk"><h3>Your results vs the odds used</h3>${cal.map(c=>`<div class="bkrow"><span>${esc(c)}</span></div>`).join('')}<div class="note">Small samples swing a lot; this is a check, not a new rate.</div></div>`:''}
 ${done.length?`<h2>Finished jobs</h2>${done.map(jobH).join('')}`:''}`}
document.addEventListener('change',e=>{const t=e.target;if(!t)return;
 if(t.id==='sjplay'){const p=t.value===''||t.value==='other'?null:scrPlays.plays.filter(p=>p.kind==='scroll')[+t.value];const set=(id,v)=>{$(id).value=v??''};
  if(!p){['#sjitem','#sjstat','#sjroll','#sjslots','#sjbase','#sjbud'].forEach(i=>set(i,''));set('#sjg','1/2/3');return}
  set('#sjitem',p.item);set('#sjstat',p.stat);set('#sjroll',p.start_roll);set('#sjslots',p.slots);set('#sjbase',p.buy);set('#sjbud',p.cash);set('#sjg',p.gains?`${p.gains.L}/${p.gains.I}/${p.gains.G}`:'1/2/3')}
 if(t.dataset&&t.dataset.f==='tier'){const o=t.selectedOptions[0],inp=t.closest('.sj').querySelector('[data-f=price]');inp.value=o.dataset.p||''}});
const num=v=>{const n=parseInt(String(v).replace(/[^0-9]/g,''),10);return Number.isFinite(n)?n:null};
async function scrPost(path,body,msg){const r=await fetch(path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});
 if(r.status===401){msg.className='msg bad';msg.innerHTML='Unlock with your PIN first: <a href="/login">Unlock</a>';return false}
 if(!r.ok){const d=await r.json().catch(()=>({}));msg.className='msg bad';msg.textContent='Not saved: '+(d.error||r.status);return false}return true}
document.addEventListener('click',async e=>{const go=e.target.closest('#sjgo'),sa=e.target.closest('[data-sa]');if(!go&&!sa)return;
 if(go){const msg=$('#sjmsg'),sel=$('#sjplay').value,p=sel&&sel!=='other'?scrPlays.plays.filter(p=>p.kind==='scroll')[+sel]:null,gs=String($('#sjg').value||'1/2/3').split('/').map(num);
  const body={client_id:(crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random()),item:$('#sjitem').value.trim(),item_id:p?p.item_id:null,stat:$('#sjstat').value.trim(),start_roll:num($('#sjroll').value),slots:num($('#sjslots').value),base_cost:num($('#sjbase').value)??0,budget:num($('#sjbud').value)??0,
   gains:{L:gs[0],I:gs[1],G:gs[2]},scrolls:p?p.all_scrolls:null,plan:p?p.steps:[],play:p?`${p.label} ${p.item} ${p.stat} ${p.start_roll}: ${p.path}`:null};
  if(!body.item||!body.stat||body.start_roll===null||!body.slots||gs.some(x=>x===null)){msg.className='msg bad';msg.textContent='Fill in item, stat, starting roll, slots and gains.';return}
  go.disabled=true;try{if(await scrPost('api/scroll/job',body,msg))await loadScroll()}catch(x){msg.className='msg bad';msg.textContent='Not saved. Try again.'}finally{go.disabled=false}return}
 const card=sa.closest('.sj'),id=+card.dataset.job,msg=card.querySelector('.msg'),a=sa.dataset.sa;let path,body={job_id:id};
 if(a==='pass'||a==='fail'){const price=num(card.querySelector('[data-f=price]').value);if(price===null){msg.className='msg bad';msg.textContent='Enter what you paid for the scroll.';return}
  path='api/scroll/step';body={job_id:id,tier:card.querySelector('[data-f=tier]').value,price,ok:a==='pass'}}
 else if(a==='void')path='api/scroll/void';else{path='api/scroll/close';body.state=a==='done'?'done':'stopped'}
 sa.disabled=true;try{if(await scrPost(path,body,msg)){await loadScroll();if(bnk)bankData().catch(()=>{})}}catch(x){msg.className='msg bad';msg.textContent='Not saved. Try again.'}finally{sa.disabled=false}});
"""
anchor = "const day=s=>s?String(s).slice(0,10):'';"
page = sub(page, anchor, JS + anchor)
s = s[:i] + json.dumps(page) + s[end:]

WHERE = "server"
s = sub(s, "'/api/plays', '/api/status'];", "'/api/plays', '/api/status', '/api/bankroll', '/api/scroll', '/api/scroll/job', '/api/scroll/step', '/api/scroll/void', '/api/scroll/close'];")
API = r"""      // v36: Bankroll + Scrolling. Reads are open; writes need the PIN session (the v31 rule above). Nothing is deleted:
      // bankroll edits keep history, an undone scroll step is marked void and stays visible.
      if (req.method === 'GET' && sub === '/api/bankroll') {
        const jobs = (await env.DB.prepare(`SELECT j.id, j.item, j.budget, j.base_cost, COALESCE((SELECT SUM(s.price) FROM scroll_steps s WHERE s.job_id = j.id AND s.void = 0), 0) AS spent FROM scroll_jobs j WHERE j.state = 'active'`).all()).results;
        return J({ now: now(), bank: await kvGet(env, 'bankroll'), jobs });
      }
      if (req.method === 'POST' && sub === '/api/bankroll') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const v = b && b.value;
        if (!b || !['cash', 'reserve'].includes(b.field) || !Number.isInteger(v) || v < 0 || v > 1e11) return J({ error: 'bad value' }, 400);
        const cur = (await kvGet(env, 'bankroll')) || {};
        const rec = { v, at: now(), src: b.field === 'cash' ? 'confirmed by Ryan on aramoflips' : 'set by Ryan on aramoflips', note: typeof b.note === 'string' ? b.note.slice(0, 120) : '' };
        cur.history = [{ field: b.field, prev: cur[b.field] ? cur[b.field].v : null, ...rec }, ...(cur.history || [])].slice(0, 50);
        cur[b.field] = rec; await kvSet(env, 'bankroll', cur);
        return J({ ok: true, bank: cur });
      }
      if (req.method === 'GET' && sub === '/api/scroll') {
        const jobs = (await env.DB.prepare(`SELECT * FROM scroll_jobs ORDER BY (state = 'active') DESC, id DESC LIMIT 30`).all()).results;
        const ids = jobs.map(j => j.id);
        const steps = ids.length ? (await env.DB.prepare(`SELECT * FROM scroll_steps WHERE job_id IN (${ids.map(() => '?').join(',')}) ORDER BY id`).bind(...ids).all()).results : [];
        return J({ now: now(), jobs, steps });
      }
      if (req.method === 'POST' && ['/api/scroll/job', '/api/scroll/step', '/api/scroll/void', '/api/scroll/close'].includes(sub)) {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!b || typeof b !== 'object') return J({ error: 'bad json' }, 400);
        const int = (x, lo, hi) => Number.isInteger(x) && x >= lo && x <= hi, str = (x, n) => typeof x === 'string' ? x.trim().slice(0, n) : '';
        if (sub === '/api/scroll/job') {
          const item = str(b.item, 60), stat = str(b.stat, 16), cid = str(b.client_id, 60);
          if (!item || !stat || !cid || !int(b.start_roll, 0, 100000) || !int(b.slots, 1, 20) || !int(b.base_cost, 0, 1e10) || !int(b.budget, 0, 1e11)) return J({ error: 'check the fields' }, 400);
          const g = b.gains && typeof b.gains === 'object' ? b.gains : {}, gains = {};
          for (const t of ['L', 'I', 'G']) { if (!int(g[t], 0, 100)) return J({ error: 'bad gains' }, 400); gains[t] = g[t]; }
          const sc = {}; if (b.scrolls && typeof b.scrolls === 'object') for (const t of ['L', 'I', 'G']) { const x = b.scrolls[t]; if (x && int(x.price, 0, 1e10)) sc[t] = { name: str(x.name, 60), price: x.price }; }
          const plan = Array.isArray(b.plan) ? b.plan.filter(t => ['L', 'I', 'G'].includes(t)).slice(0, 20) : [];
          await env.DB.prepare('INSERT OR IGNORE INTO scroll_jobs (client_id, created, item, item_id, stat, start_roll, slots, base_cost, budget, gains, scrolls, plan, play, state) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)')
            .bind(cid, now(), item, int(b.item_id, 1, 1e8) ? b.item_id : null, stat, b.start_roll, b.slots, b.base_cost, b.budget, JSON.stringify(gains), JSON.stringify(sc), JSON.stringify(plan), str(b.play, 200) || null, 'active').run();
          return J({ ok: true });
        }
        const job = int(b.job_id, 1, 1e9) ? await env.DB.prepare('SELECT * FROM scroll_jobs WHERE id=?').bind(b.job_id).first() : null;
        if (!job) return J({ error: 'unknown job' }, 404);
        if (job.state !== 'active') return J({ error: 'job is closed' }, 409);
        if (sub === '/api/scroll/step') {
          if (!['L', 'I', 'G'].includes(b.tier) || typeof b.ok !== 'boolean' || !int(b.price, 0, 1e10)) return J({ error: 'check the fields' }, 400);
          const used = await env.DB.prepare('SELECT COUNT(*) AS n FROM scroll_steps WHERE job_id=? AND void=0').bind(job.id).first();
          if (used.n >= job.slots) return J({ error: 'no slots left' }, 409);
          await env.DB.prepare('INSERT INTO scroll_steps (job_id, ts, tier, price, ok, void) VALUES (?,?,?,?,?,0)').bind(job.id, now(), b.tier, b.price, b.ok ? 1 : 0).run();
          return J({ ok: true });
        }
        if (sub === '/api/scroll/void') {
          const last = await env.DB.prepare('SELECT id FROM scroll_steps WHERE job_id=? AND void=0 ORDER BY id DESC LIMIT 1').bind(job.id).first();
          if (!last) return J({ error: 'nothing to undo' }, 409);
          await env.DB.prepare('UPDATE scroll_steps SET void=1, void_at=? WHERE id=?').bind(now(), last.id).run();
          return J({ ok: true });
        }
        if (!['done', 'stopped'].includes(b.state)) return J({ error: 'bad state' }, 400);
        await env.DB.prepare('UPDATE scroll_jobs SET state=?, closed_at=? WHERE id=?').bind(b.state, now(), job.id).run();
        return J({ ok: true });
      }
      // v35: Plays and Status tabs (open reads)."""
s = sub(s, "      // v35: Plays and Status tabs (open reads).", API)

# second pass (after the first test copy): hide edit controls when read-only; reserve line wording; even bar widths.
WHERE = "page2"
enc = lambda t: json.dumps(t)[1:-1]
s = sub(s, enc(".hint{background:#2a2410;"), enc(".bkrow>span{flex:1;min-width:0}body.ro .sjb,body.ro .sjf,body.ro #sjnew,body.ro #bank .frm{display:none!important}\n.hint{background:#2a2410;"))
s = sub(s, enc("${b.reserve?esc(b.reserve.note||b.reserve.src||''):''} Your call;"), enc("${b.reserve?esc(b.reserve.src||'')+(b.reserve.note?' · '+esc(b.reserve.note):'')+'. ':''}Your call;"))

OUT.write_text(s, encoding="utf-8")
SPEC["sha"] = hashlib.sha256(s.encode()).hexdigest()
(ROOT / "site/worker/patch_v36.spec.json").write_text(json.dumps(SPEC))
src = subprocess.run(["git", "-C", str(ROOT), "show", "a9406f6:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
enc = lambda t: json.dumps(t)[1:-1]
flat = [[enc(o), enc(n)] for o, n in SPEC["page"]] + SPEC["server"] + SPEC["page2"]
t = src
for o, n in flat:
    assert t.count(o) >= 1, o[:60]
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == SPEC["sha"], "flat replacements do not reproduce the build"
(ROOT / "site/worker/patch_v36.flat.json").write_text(json.dumps({"sha": SPEC["sha"], "base": EXPECT, "r": flat}))
print("wrote", OUT, len(s), "chars, sha256", SPEC["sha"][:16])
