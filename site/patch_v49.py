"""v49: Training tab, an editable leveling route with a speedrun timer (Ryan, Dec 12 2026: "maybe built into the aramo site as
a training guide that can be adjusted", with checkpoints "like streamers use for speedruns").

Input : site/worker/index.js as committed for v48 (commit 66f4b25). Output: v49 + patch_v49.flat.json.
D1    : training_routes (every edit is a new version) and training_runs (a hidden run is marked void, never deleted), created
        before deploy (site/v49_schema.sql); version 1 of route '1-10' is seeded from site/v49_seed.json (guides/leveling-1-10.md).
Server: GET /api/training; POST /api/training/route (new version), /api/training/run (save a run), /api/training/void (hide a run).
        All behind the PIN session like every other route since v47.
Page  : 9th tab "Train". Big timer with the current checkpoint and what to do there; Start / Split / Undo / Skip / Reset; each
        checkpoint shows its time, +/- against your best run (PB) and gold when it's your best ever for that checkpoint;
        sum of best; run history; the full route with notes; and an editor (add, remove, move, rename steps; mark checkpoints).
        A run in progress lives in this browser (localStorage), so a reload or a locked phone doesn't lose it. Space splits on a
        keyboard. The screen is kept awake while a run is going (where the browser allows it).
Run   : python3 -I site/patch_v49.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "0b0893af42b08ebc54a8d79c91685445c1960345010e7f4404bf7ac410552195"
src = subprocess.run(["git", "-C", str(ROOT), "show", "66f4b25:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v48 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]

i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)
assert json.dumps(page) == s[i:end], "page is not in canonical json.dumps form"


def raw(old, new):
    global s
    assert s.count(old) == 1, f"expected 1 match, found {s.count(old)}: {old[:80]!r}"
    FLAT.append([old, new]); s = s.replace(old, new)


def pg(old, new, count=1):
    """An edit inside the page; applied to the encoded page so the flat list replays on the live file."""
    global s
    assert page.count(old) == count, f"page: expected {count}, found {page.count(old)}: {old[:80]!r}"
    o, n = enc(old), enc(new)
    assert s.count(o) == count, f"encoded: expected {count}, found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


CSS = r"""
/* v49 Training: nine tabs (rows of five on phones), timer and route */
@media(max-width:899px){.tabs{grid-template-columns:repeat(5,1fr)}}
.tclk{font-size:58px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.02em;text-align:center;line-height:1.1;margin:4px 0}
.tclk.ahead{color:#6fd28f}.tclk.behind{color:#ff9c98}.tclk.idle{color:var(--dim)}
.tcur{text-align:center;font-size:19px;font-weight:750;margin:6px 0 2px}.tnum{text-align:center;font-size:12px;color:var(--dim)}
.tdet{font-size:14px;color:var(--dim);text-align:center;white-space:pre-wrap;margin:4px 0}
.tbtn{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:10px}
.tbtn button{min-height:46px;font-size:15px;border-radius:10px;border:1px solid var(--line);background:transparent;color:var(--txt);font-weight:650}
.tbtn .big{grid-column:1/-1;min-height:86px;font-size:26px;background:#1f9d55;border-color:#1f9d55;color:#fff}
.tbtn .big.go{background:#2a6fdb;border-color:#2a6fdb}.tbtn button:disabled{opacity:.4}
.tspl{width:100%;border-collapse:collapse;font-size:14px}.tspl td{padding:7px 4px;border-top:1px solid var(--line);vertical-align:top}
.tspl td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.tspl tr.cur td{background:#1d2a3a}
.tspl .g{color:#f2c94c}.tspl .up{color:#ff9c98}.tspl .dn{color:#6fd28f}.tspl .sk{color:var(--dim)}
.tspl tr.tg td{color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.06em;padding-top:12px;border-top:0}
.tst{padding:8px 0;border-top:1px solid var(--line)}.tst .tt{font-weight:650}.tst .tt i{font-style:normal;font-size:12px;color:var(--dim);margin-left:6px}
.tst .td{white-space:pre-wrap;font-size:14px;color:var(--dim);margin-top:2px}.tnotes{white-space:pre-wrap;font-size:14px;color:var(--dim)}
.ted .row{border:1px solid var(--line);border-radius:10px;padding:8px;margin:8px 0;display:grid;gap:6px}
.ted input[type=text],.ted textarea{width:100%;background:#0e1216;color:var(--txt);border:1px solid var(--line);border-radius:8px;padding:8px;font:inherit;font-size:16px}
.ted textarea{min-height:64px;resize:vertical}.ted .ctl{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.ted .ctl button,.ted .act button{min-height:38px;padding:0 12px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--txt);font-size:14px}
.ted .act{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.ted .act .pri{background:#2a6fdb;border-color:#2a6fdb;color:#fff;font-weight:650}
.ted label.ck{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--dim)}.ted .msg{font-size:13px;color:var(--dim)}.ted .msg.bad{color:#ff9c98}
.thist .bkrow .d{display:block}.thist button{min-height:30px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:transparent;color:var(--dim);font-size:12px}
"""
pg("@media(min-width:900px){.tabs{max-width:820px}}", "@media(min-width:900px){.tabs{max-width:920px}}" + CSS)
pg('<button role="tab" data-tab="status" id="tabstatus" aria-controls="tab-status">Status</button>',
   '<button role="tab" data-tab="status" id="tabstatus" aria-controls="tab-status">Status</button><button role="tab" data-tab="train" id="tabtrain" aria-controls="tab-train">Train</button>')
pg('<section id="tab-status" role="tabpanel" aria-labelledby="tabstatus" hidden>',
   '<section id="tab-train" role="tabpanel" aria-labelledby="tabtrain" hidden><div id="train"><div class="empty">Loading training…</div></div></section>\n'
   '<section id="tab-status" role="tabpanel" aria-labelledby="tabstatus" hidden>')
pg("['#ledger','#alerts','#shop','#plays','#status','#scroll','#bank']", "['#ledger','#alerts','#shop','#plays','#status','#scroll','#bank','#train']", count=2)
pg(" ['hits','plays','scroll','bank','ledger','shop','alerts','status'].forEach(x=>{$('#tab-'+x).hidden=x!==t});",
   " ['hits','plays','scroll','bank','ledger','shop','alerts','status','train'].forEach(x=>{$('#tab-'+x).hidden=x!==t});")
pg("if(t==='scroll')loadScroll();if(t==='bank')loadBank()}", "if(t==='scroll')loadScroll();if(t==='bank')loadBank();if(t==='train')loadTrain()}")
pg("const TABS=['hits','plays','scroll','bank','ledger','shop','alerts','status'];", "const TABS=['hits','plays','scroll','bank','ledger','shop','alerts','status','train'];")
pg("const T=['hits','plays','scroll','bank','ledger','shop','alerts','status'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%8;else if(e.key==='ArrowLeft')i=(i+7)%8;else if(e.key==='Home')i=0;else if(e.key==='End')i=7;",
   "const T=['hits','plays','scroll','bank','ledger','shop','alerts','status','train'];let i=T.indexOf(tab);if(e.key==='ArrowRight')i=(i+1)%9;else if(e.key==='ArrowLeft')i=(i+8)%9;else if(e.key==='Home')i=0;else if(e.key==='End')i=8;")

JS = r"""
// ---- v49 Training: an editable route plus a speedrun timer. A run in progress lives in localStorage ('trn_run') so a reload
// or a locked phone keeps it; it's saved to the site when it finishes or is reset. Comparisons: PB = fastest finished run;
// gold = best ever time for that checkpoint's own segment; sum of best = the best possible run from those segments.
let trn=null,trnEd=null,trnMsg='',trnLock=null,trnSt=null;
const TRK='trn_run',TSLUG='1-10';
const tms=ms=>{if(ms==null)return '—';const a=Math.abs(ms),h=Math.floor(a/3600000),m=Math.floor(a/60000)%60,sc=Math.floor(a/1000)%60,d=Math.floor(a/100)%10;return (h?h+':'+String(m).padStart(2,'0'):m)+':'+String(sc).padStart(2,'0')+'.'+d};
const tdl=ms=>{if(ms==null)return '';const a=Math.abs(ms);return (ms>0?'+':ms<0?'−':'±')+(a<60000?(Math.floor(a/100)/10).toFixed(1):tms(a))};
const tRun=()=>{try{return JSON.parse(localStorage.getItem(TRK)||'null')}catch(e){return null}};
const tSet=r=>{if(r)localStorage.setItem(TRK,JSON.stringify(r));else localStorage.removeItem(TRK)};
const tCps=()=>((trn&&trn.route&&trn.route.doc.steps)||[]).filter(x=>x.split!==false);
async function loadTrain(){try{const r=await fetch('api/training?slug='+TSLUG,{cache:'no-store'});if(!r.ok)throw r.status;trn=await r.json();if(!trnEd)renderTrain()}
 catch(e){$('#train').innerHTML='<div class="flagbanner">Could not load training. Retrying when you come back to this tab.</div>'}}
function tStats(){const runs=(trn.runs||[]).map(r=>({...r,sp:JSON.parse(r.splits||'[]')}));const done=runs.filter(r=>r.done&&r.total!=null);
 const pb=done.reduce((b,r)=>!b||r.total<b.total?r:b,null),pbAt={},best={};
 if(pb)pb.sp.forEach(x=>{if(x.ms!=null)pbAt[x.t]=x.ms});
 for(const r of runs){let prev=0,ok=true;for(const x of r.sp){if(x.ms==null){ok=false;continue}if(ok){const seg=x.ms-prev;if(seg>0&&(best[x.t]==null||seg<best[x.t]))best[x.t]=seg}prev=x.ms;ok=true}}
 const cps=tCps(),sob=cps.length&&cps.every(c=>best[c.title]!=null)?cps.reduce((t,c)=>t+best[c.title],0):null;
 return {runs,done,pb,pbAt,best,sob}}
function tNow(r){return r?(r.end||Date.now())-r.start:0}
function tLive(){const r=tRun(),el=$('#trnclock');if(!el)return;if(!r){el.textContent=tms(0);el.className='tclk idle';return}
 const ms=tNow(r);el.textContent=tms(ms);if(r.end){el.className='tclk';return}
 const st=trnSt,i=r.times.length,t=r.steps[i],pb=st&&t?st.pbAt[t]:null;el.className='tclk'+(pb==null?'':ms>pb?' behind':' ahead')}
setInterval(()=>{if(tab==='train')tLive()},100);
function renderTrain(){const d=trn.route&&trn.route.doc;if(!d){$('#train').innerHTML='<div class="note">No route saved yet.</div>';return}
 const st=trnSt=tStats(),r=tRun(),cps=r?r.steps:tCps().map(c=>c.title),i=r?r.times.length:-1,cur=r&&!r.end?cps[i]:null,step=cur?d.steps.find(x=>x.title===cur):null;
 const old=r&&r.ver!==trn.route.ver?'<div class="hint">This run started on an older version of the route; it keeps its own checkpoints.</div>':'';
 let prev=0,grp=null;const rows=cps.map((t,k)=>{const ms=r?r.times[k]:undefined,g=(d.steps.find(x=>x.title===t)||{}).group||'';
  let seg=null;if(ms!=null){seg=ms-prev;prev=ms}const pb=st.pbAt[t],gold=seg!=null&&(st.best[t]==null||seg<st.best[t]);
  const dl=ms!=null&&pb!=null?ms-pb:null,head=g&&g!==grp?`<tr class="tg"><td colspan="3">${esc(g)}</td></tr>`:'';grp=g;
  const right=ms===null?'<span class="sk">skipped</span>':ms!=null?tms(ms):pb!=null?`<span class="sk">${tms(pb)}</span>`:'';
  return head+`<tr class="${k===i&&r&&!r.end?'cur':''}"><td>${esc(t)}</td><td class="n ${gold?'g':dl==null?'':dl>0?'up':'dn'}">${gold&&ms!=null?'★ ':''}${dl!=null?tdl(dl):''}</td><td class="n">${right}</td></tr>`}).join('');
 const last=r&&r.end?r.times[r.times.length-1]:null;
 $('#train').innerHTML=`<div class="bk"><h3>${esc(d.name||'Route')}</h3>
 <div id="trnclock" class="tclk idle">${tms(tNow(r))}</div>
 ${r&&!r.end?`<div class="tnum">Checkpoint ${i+1} of ${cps.length}</div><div class="tcur">${esc(cur||'')}</div>${step&&step.detail?`<div class="tdet">${esc(step.detail)}</div>`:''}`:''}
 ${r&&r.end?`<div class="tcur">Finished ${tms(last)}${st.pb&&last!=null?' · '+(last<st.pb.total?'new best!':tdl(last-st.pb.total)+' vs best'):''}</div>`:''}
 ${!r?`<div class="tnum">${cps.length} checkpoints · best ${st.pb?tms(st.pb.total):'none yet'} · best possible ${st.sob!=null?tms(st.sob):'—'}</div>`:''}${old}
 <div class="tbtn">${!r?'<button class="big go" data-tr="start">Start</button>':r.end?'<button class="big go" data-tr="save">Save run</button>':`<button class="big" data-tr="split">${i===cps.length-1?'Finish':'Split'}</button>`}
 ${r&&!r.end?`<button data-tr="undo" ${i?'':'disabled'}>Undo split</button><button data-tr="skip" ${i<cps.length-1?'':'disabled'}>Skip</button><button data-tr="reset">Reset</button>`:''}
 ${r&&r.end?'<button data-tr="undo">Undo finish</button><button data-tr="discard">Discard</button><span></span>':''}</div>
 ${trnMsg?`<div class="note">${esc(trnMsg)}</div>`:''}
 <div class="note">Space bar splits on a keyboard. ★ = your best ever for that checkpoint; +/− is against your best run.</div></div>
 <div class="bk"><h3>Checkpoints</h3><table class="tspl">${rows}</table></div>
 <div class="bk"><h3>Route</h3>${d.steps.map(x=>`<div class="tst"><div class="tt">${esc(x.title)}${x.split===false?'<i>note</i>':''}${x.group?`<i>${esc(x.group)}</i>`:''}</div>${x.detail?`<div class="td">${esc(x.detail)}</div>`:''}</div>`).join('')}
 ${d.notes?`<div class="tst"><div class="tt">Notes</div><div class="tnotes">${esc(d.notes)}</div></div>`:''}
 <div class="act ted"><div class="act"><button data-te="open">Edit route</button></div></div><div class="note">Version ${trn.route.ver}, saved ${ago(trn.route.created)}. Every edit is kept as a new version.</div></div>
 <div class="bk thist"><h3>Runs</h3>${st.runs.slice(0,15).map(x=>{const n=x.sp.filter(y=>y.ms!=null).length;return `<div class="bkrow"><span>${x.done?tms(x.total):'reset after '+n+' of '+x.sp.length}${st.pb&&x.id===st.pb.id?' <b class="g">best</b>':''}<span class="d">${new Date(x.started*1000).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}</span></span><button data-tv="${x.id}">Hide</button></div>`}).join('')||'<div class="note">No runs yet.</div>'}</div>`;
 tLive()}
async function tWake(on){try{if(on&&!trnLock&&navigator.wakeLock){trnLock=await navigator.wakeLock.request('screen');trnLock.addEventListener('release',()=>{trnLock=null})}if(!on&&trnLock){await trnLock.release();trnLock=null}}catch(e){}}
document.addEventListener('visibilitychange',()=>{const r=tRun();if(document.visibilityState==='visible'&&r&&!r.end)tWake(true)});
async function tSave(r,done){const body={client_id:r.cid,slug:TSLUG,ver:r.ver,started:Math.floor(r.start/1000),splits:r.steps.map((t,k)=>({t,ms:r.times[k]===undefined?null:r.times[k]})),total:done?r.times[r.times.length-1]:null,done};
 const x=await fetch('api/training/run',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});if(!x.ok)throw x.status}
async function tAct(a){let r=tRun();trnMsg='';
 if(a==='start'){r={cid:(crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random()),ver:trn.route.ver,start:Date.now(),steps:tCps().map(c=>c.title),times:[]};tSet(r);tWake(true)}
 else if(!r)return;
 else if(a==='split'||a==='skip'){if(r.end)return;const ms=Date.now()-r.start;r.times.push(a==='skip'?null:ms);if(r.times.length>=r.steps.length){if(a==='skip')r.times[r.times.length-1]=ms;r.end=r.start+ms;tWake(false)}tSet(r);if(r.end)return tAct('save')}
 else if(a==='undo'){if(r.end){delete r.end;r.times.pop();tWake(true)}else r.times.pop();tSet(r)}
 else if(a==='save'){try{await tSave(r,true);tSet(null);trnMsg='Run saved.';await loadTrain();return}catch(e){trnMsg='Not saved yet ('+e+'). Tap Save run to try again.'}}
 else if(a==='reset'){if(!confirm('Reset this run? Checkpoints you reached are saved as an unfinished run, so their times still count.'))return;
  try{if(r.times.some(x=>x!=null))await tSave(r,false);tSet(null);tWake(false);trnMsg='Run reset.';await loadTrain();return}catch(e){trnMsg='Could not save the unfinished run ('+e+'). Try again, or Discard.'}}
 else if(a==='discard'){if(!confirm('Discard this run without saving it?'))return;tSet(null);tWake(false)}
 renderTrain()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-tr]');if(b){b.disabled=true;tAct(b.dataset.tr).finally(()=>{b.disabled=false});return}
 const v=e.target.closest('[data-tv]');if(v){if(!confirm('Hide this run? It stays in the records but no longer counts.'))return;
  fetch('api/training/void',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({id:+v.dataset.tv})}).then(()=>loadTrain())}});
document.addEventListener('keydown',e=>{if(tab!=='train'||trnEd||e.code!=='Space'||e.repeat)return;const a=document.activeElement;if(a&&/INPUT|TEXTAREA|SELECT|BUTTON/.test(a.tagName))return;
 const r=tRun();e.preventDefault();tAct(!r?'start':r.end?'save':'split')});
// editor: a copy of the route; nothing is saved until "Save route", which adds a new version.
function renderTed(){const d=trnEd;$('#train').innerHTML=`<div class="bk ted"><h3>Edit route</h3>
 <label for="ten">Name</label><input type="text" id="ten" data-tn="name" value="${esc(d.name||'')}">
 ${d.steps.map((x,k)=>`<div class="row"><div class="ctl"><b>${k+1}</b><button data-te="up" data-i="${k}" ${k?'':'disabled'} aria-label="Move up">↑</button><button data-te="down" data-i="${k}" ${k<d.steps.length-1?'':'disabled'} aria-label="Move down">↓</button><button data-te="ins" data-i="${k}">+ below</button><button data-te="del" data-i="${k}">Remove</button>
 <label class="ck"><input type="checkbox" data-tf="split" data-i="${k}" ${x.split!==false?'checked':''}> checkpoint</label></div>
 <input type="text" placeholder="Group (e.g. Maple Island)" data-tf="group" data-i="${k}" value="${esc(x.group||'')}"><input type="text" placeholder="Checkpoint name" data-tf="title" data-i="${k}" value="${esc(x.title||'')}">
 <textarea placeholder="What to do" data-tf="detail" data-i="${k}">${esc(x.detail||'')}</textarea></div>`).join('')}
 <div class="act"><button data-te="ins" data-i="${d.steps.length-1}">+ Add step</button></div>
 <label for="tno">Notes</label><textarea id="tno" data-tn="notes" style="min-height:120px">${esc(d.notes||'')}</textarea>
 <div class="act"><button class="pri" data-te="save">Save route</button><button data-te="cancel">Cancel</button></div><div class="msg" id="temsg"></div>
 <div class="note">Runs compare checkpoints by name: renaming one starts its best times fresh.</div></div>`}
document.addEventListener('input',e=>{const t=e.target;if(!trnEd||!t.dataset)return;if(t.dataset.tn)trnEd[t.dataset.tn]=t.value;
 if(t.dataset.tf){const x=trnEd.steps[+t.dataset.i];x[t.dataset.tf]=t.type==='checkbox'?t.checked:t.value}});
document.addEventListener('change',e=>{const t=e.target;if(trnEd&&t.dataset&&t.dataset.tf==='split')trnEd.steps[+t.dataset.i].split=t.checked});
document.addEventListener('click',async e=>{const b=e.target.closest('[data-te]');if(!b)return;const a=b.dataset.te,k=+b.dataset.i,S=trnEd&&trnEd.steps;
 if(a==='open'){trnEd=JSON.parse(JSON.stringify(trn.route.doc));renderTed();return}
 if(a==='cancel'){trnEd=null;renderTrain();return}
 if(a==='up'&&k>0)[S[k-1],S[k]]=[S[k],S[k-1]];else if(a==='down'&&k<S.length-1)[S[k+1],S[k]]=[S[k],S[k+1]];
 else if(a==='ins')S.splice(k+1,0,{group:(S[k]||{}).group||'',title:'',detail:'',split:true});
 else if(a==='del'){if(!confirm('Remove step '+(k+1)+(S[k].title?' ('+S[k].title+')':'')+'?'))return;S.splice(k,1)}
 else if(a==='save'){const m=$('#temsg'),cp=S.filter(x=>x.split!==false).map(x=>x.title.trim());
  if(S.some(x=>!String(x.title||'').trim())){m.className='msg bad';m.textContent='Every step needs a name.';return}
  if(new Set(cp).size!==cp.length){m.className='msg bad';m.textContent='Two checkpoints have the same name; times are matched by name.';return}
  if(!cp.length){m.className='msg bad';m.textContent='Mark at least one step as a checkpoint.';return}
  b.disabled=true;try{const r=await fetch('api/training/route',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({slug:TSLUG,doc:trnEd})});
   if(!r.ok){const j=await r.json().catch(()=>({}));throw j.error||r.status}trnEd=null;trnMsg='Route saved as a new version.';await loadTrain();renderTrain()}
  catch(x){m.className='msg bad';m.textContent='Not saved: '+x}finally{b.disabled=false}return}
 renderTed()});
"""
anchor = "const day=s=>s?String(s).slice(0,10):'';"
pg(anchor, JS + anchor)

# server
raw("'/api/hold', '/api/equip', '/api/itemlist'];", "'/api/hold', '/api/equip', '/api/itemlist', '/api/training', '/api/training/route', '/api/training/run', '/api/training/void'];")
API = r"""      // v49: Training. Route edits add a version; runs are kept (hidden ones marked void). PIN session required (v47).
      if (sub.startsWith('/api/training')) {
        const slug = (u.searchParams.get('slug') || '1-10').slice(0, 20);
        if (req.method === 'GET' && sub === '/api/training') {
          const route = await env.DB.prepare('SELECT ver, doc, created FROM training_routes WHERE slug=? ORDER BY ver DESC LIMIT 1').bind(slug).first();
          const runs = (await env.DB.prepare('SELECT id, ver, started, saved, splits, total, done FROM training_runs WHERE slug=? AND void=0 ORDER BY id DESC LIMIT 200').bind(slug).all()).results;
          return J({ now: now(), route: route ? { ver: route.ver, created: route.created, doc: JSON.parse(route.doc) } : null, runs });
        }
        if (req.method !== 'POST') return J({ error: 'method' }, 405);
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!b || typeof b !== 'object') return J({ error: 'bad json' }, 400);
        const str = (x, n) => typeof x === 'string' ? x.trim().slice(0, n) : '', int = (x, lo, hi) => Number.isInteger(x) && x >= lo && x <= hi;
        const bslug = str(b.slug, 20) || '1-10';
        if (sub === '/api/training/route') {
          const d = b.doc;
          if (!d || typeof d !== 'object' || !Array.isArray(d.steps) || !d.steps.length || d.steps.length > 80) return J({ error: 'route needs 1 to 80 steps' }, 400);
          const steps = d.steps.map(x => ({ group: str(x && x.group, 40), title: str(x && x.title, 80), detail: str(x && x.detail, 1500), split: !(x && x.split === false) }));
          if (steps.some(x => !x.title)) return J({ error: 'every step needs a name' }, 400);
          const cp = steps.filter(x => x.split).map(x => x.title);
          if (!cp.length) return J({ error: 'mark at least one checkpoint' }, 400);
          if (new Set(cp).size !== cp.length) return J({ error: 'checkpoint names must be different' }, 400);
          const doc = { name: str(d.name, 80) || 'Route', notes: str(d.notes, 6000), steps };
          await env.DB.prepare('INSERT INTO training_routes (slug, doc, created) VALUES (?,?,?)').bind(bslug, JSON.stringify(doc), now()).run();
          return J({ ok: true });
        }
        if (sub === '/api/training/run') {
          const cid = str(b.client_id, 60);
          if (!cid || !int(b.started, 1e9, 1e10) || !Array.isArray(b.splits) || !b.splits.length || b.splits.length > 80 || typeof b.done !== 'boolean') return J({ error: 'check the fields' }, 400);
          const sp = b.splits.map(x => ({ t: str(x && x.t, 80), ms: x && int(x.ms, 0, 864e5) ? x.ms : null }));
          if (sp.some(x => !x.t)) return J({ error: 'bad split' }, 400);
          const total = b.done ? (int(b.total, 1, 864e5) ? b.total : null) : null;
          if (b.done && total === null) return J({ error: 'bad total' }, 400);
          await env.DB.prepare('INSERT OR IGNORE INTO training_runs (client_id, slug, ver, started, saved, splits, total, done) VALUES (?,?,?,?,?,?,?,?)')
            .bind(cid, bslug, int(b.ver, 1, 1e9) ? b.ver : null, b.started, now(), JSON.stringify(sp), total, b.done ? 1 : 0).run();
          return J({ ok: true });
        }
        if (sub === '/api/training/void') {
          if (!int(b.id, 1, 1e9)) return J({ error: 'bad id' }, 400);
          await env.DB.prepare('UPDATE training_runs SET void=1, void_at=? WHERE id=? AND void=0').bind(now(), b.id).run();
          return J({ ok: true });
        }
        return J({ error: 'not found' }, 404);
      }
      // v35: Plays and Status tabs (open reads)."""
raw("      // v35: Plays and Status tabs (open reads).", API)

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    assert t.count(o) >= 1, o[:60]
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v49.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v49 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
