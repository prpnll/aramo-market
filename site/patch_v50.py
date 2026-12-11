"""v50 (Ryan, Dec 12 2026):
  1. "Unlock every pin lock completely behind the initial pin lock." The sign-in PIN stays; past it nothing asks again:
     ON no longer asks for the PIN (the session is enough), and the page no longer starts in read-only mode.
     Changing the PIN itself still asks for the old PIN, so a lost phone with a live session can't lock Ryan out; it moves to a
     small "Change PIN" link by the switch (it used to sit inside the ON prompt).
  2. Train tab: "the training guide extremely specific, and the timer somewhat vague ... Each step in the guide, spoonfed. The
     timer, spaced out a bit." A run now walks the route one small step at a time: one big Done button. When the step just done
     is a checkpoint, the timer records the split by itself. Only a few steps are checkpoints. The screen shows the step to do
     now (big), this stretch's list with ticks, and a quiet "next checkpoint" line; the clock is smaller. Back undoes a step
     (and its split if it was a checkpoint). The route's last step must be a checkpoint (server and editor check it).

Input : site/worker/index.js as committed for v49 (commit 35e5eba). Output: v50 + patch_v50.flat.json.
Run   : python3 -I site/patch_v50.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "e4cc4a616317923ab271eabe3456a56045a00307e796e3cd029495051c9ebefd"
src = subprocess.run(["git", "-C", str(ROOT), "show", "35e5eba:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v49 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]
i = s.index("const PAGE = ") + len("const PAGE = ")
page, end = json.JSONDecoder().raw_decode(s, i)
assert json.dumps(page) == s[i:end]


def raw(old, new):
    global s
    assert s.count(old) == 1, f"expected 1 match, found {s.count(old)}: {old[:80]!r}"
    FLAT.append([old, new]); s = s.replace(old, new)


def pg(old, new, count=1):
    global s
    assert page.count(old) == count, f"page: expected {count}, found {page.count(old)}: {old[:80]!r}"
    o, n = enc(old), enc(new)
    assert s.count(o) == count, f"encoded: expected {count}, found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


# ---- 1. PIN gates past sign-in
raw("""        if (b.state === 'on') {
          const pc = await pinCheck(env, b.pin);
          if (pc.status !== 'ok') return J({ error: 'pin_required', reason: pc.status, ...(pc.tries_left !== undefined ? { tries_left: pc.tries_left } : {}), ...(pc.retry_in_s ? { retry_in_s: pc.retry_in_s } : {}) }, 403);
        }
""", """        // v50: the sign-in session is enough to turn ON (Ryan: one PIN, at the door). Only a PIN change still asks for the old PIN.
""")
raw("// The session never turns the switch ON: that still asks for the PIN again.", "// v50: past sign-in nothing asks for the PIN again (ON included); only changing the PIN needs the old one.")
pg('</head><body class="ro">', '</head><body>')
pg('<div class="pinbox" id="pinbox" hidden></div>', '<div class="pinbox" id="pinbox" hidden></div><button class="pchg" id="pinchg0" type="button">Change PIN</button>')
pg(".pinbox .go{background:var(--buy);width:100%}", ".pinbox .go{background:var(--buy);width:100%}.pchg{margin-top:8px;background:none;border:0;color:var(--dim);font-size:13px;text-decoration:underline;padding:6px 0}")
pg(" if(!sw)return;showPin(sw.pin_set?'on':'setup')});",
   " if(!sw)return;if(sw.pin_set)setSw('on');else showPin('setup')});\ndocument.addEventListener('click',e=>{if(e.target.closest('#pinchg0'))showPin(sw&&sw.pin_set?'change':'setup')});")

# ---- 2. Train tab: step-by-step runs
pg(".tclk{font-size:58px;", ".tclk{font-size:40px;")
CSS2 = r"""
.tnow{background:#13202e;border:1px solid #2a4a6b;border-radius:12px;padding:12px;margin:10px 0}
.tnow .k{font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.06em}.tnow .t{font-size:21px;font-weight:750;margin:4px 0}
.tnow .d{font-size:16px;line-height:1.45;white-space:pre-wrap}.tnow.cp{border-color:#9a7a20;background:#2a2410}
.tlist{margin:8px 0 0;padding:0;list-style:none;font-size:14px}.tlist li{padding:5px 0;border-top:1px solid var(--line);display:flex;gap:8px}
.tlist li.dn{color:var(--dim);text-decoration:line-through}.tlist li.cur{font-weight:700}.tlist li .m{width:24px;flex:none;text-align:right;color:var(--dim);font-variant-numeric:tabular-nums}
.tnext{font-size:13px;color:var(--dim);text-align:center;margin-top:4px}
"""
pg(".thist .bkrow .d{display:block}", CSS2 + ".thist .bkrow .d{display:block}")

old_js = page[page.index("// ---- v49 Training:"):page.index("const day=s=>s?String(s).slice(0,10):'';")]
JS = r"""// ---- v49/v50 Training: an editable route plus a speedrun timer. v50: a run walks the route one small step at a time (one big
// Done button); finishing a checkpoint step records its split by itself, so the timer needs no attention. A run in progress
// lives in localStorage ('trn_run') with its own copy of the route, so a reload, a locked phone or a route edit doesn't lose it.
// Comparisons: PB = fastest finished run; gold = best ever time for that checkpoint's segment; sum of best = best possible run.
let trn=null,trnEd=null,trnMsg='',trnLock=null,trnSt=null;
const TRK='trn_run',TSLUG='1-10';
const tms=ms=>{if(ms==null)return '—';const a=Math.abs(ms),h=Math.floor(a/3600000),m=Math.floor(a/60000)%60,sc=Math.floor(a/1000)%60,d=Math.floor(a/100)%10;return (h?h+':'+String(m).padStart(2,'0'):m)+':'+String(sc).padStart(2,'0')+'.'+d};
const tmin=ms=>ms==null?'—':ms<60000?'under a minute':Math.round(ms/60000)+' min';
const tdl=ms=>{if(ms==null)return '';const a=Math.abs(ms);return (ms>0?'+':ms<0?'−':'±')+(a<60000?(Math.floor(a/100)/10).toFixed(1):tms(a))};
const tRun=()=>{try{const r=JSON.parse(localStorage.getItem(TRK)||'null');if(r&&!r.route&&trn&&trn.route){r.route=trn.route.doc.steps;let k=0,c=0;while(k<r.route.length&&c<r.times.length){if(r.route[k].split!==false)c++;k++}r.pos=k}return r}catch(e){return null}};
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
 const st=trnSt,t=r.steps[r.times.length],pb=st&&t?st.pbAt[t]:null;el.className='tclk'+(pb==null?'':ms>pb?' behind':' ahead')}
setInterval(()=>{if(tab==='train')tLive()},250);
function renderTrain(){const d=trn.route&&trn.route.doc;if(!d){$('#train').innerHTML='<div class="note">No route saved yet.</div>';return}
 const st=trnSt=tStats(),r=tRun(),cps=r?r.steps:tCps().map(c=>c.title),ci=r?r.times.length:-1;
 let main='';
 if(!r){const n=d.steps.length;main=`<div class="tnum">${n} steps · ${cps.length} timer checkpoints · best ${st.pb?tms(st.pb.total):'none yet'}${st.sob!=null?' · best possible '+tms(st.sob):''}</div>
  <div class="tbtn"><button class="big go" data-tr="start">Start</button></div>
  <div class="note">Press Done after each step. The timer records its checkpoints by itself; you never need to look at it.</div>`}
 else if(r.end){const last=r.times[r.times.length-1];main=`<div class="tcur">Finished ${tms(last)}${st.pb&&last!=null?' · '+(last<st.pb.total?'new best!':tdl(last-st.pb.total)+' vs best'):''}</div>
  <div class="tbtn"><button class="big go" data-tr="save">Save run</button><button data-tr="back">Back one step</button><button data-tr="discard">Discard</button><span></span></div>`}
 else{const R=r.route,p=r.pos,step=R[p]||{},cp=step.split!==false;let a=p;while(a>0&&R[a-1].split===false)a--;let b=p;while(b<R.length-1&&R[b].split===false)b++;
  const pbn=st.pbAt[cps[ci]];
  main=`<div class="tnext">Next checkpoint ${ci+1} of ${cps.length}: <b>${esc(cps[ci]||'')}</b>${pbn!=null?' · your best got there at '+tmin(pbn):''}</div>
  <div class="tnow ${cp?'cp':''}"><div class="k">Step ${p+1} of ${R.length}${cp?' · checkpoint':''}${step.group?' · '+esc(step.group):''}</div><div class="t">${esc(step.title||'')}</div>${step.detail?`<div class="d">${esc(step.detail)}</div>`:''}</div>
  <div class="tbtn"><button class="big" data-tr="next">${p===R.length-1?'Done: finish':'Done'}</button><button data-tr="back" ${p?'':'disabled'}>Back</button><button data-tr="reset">Reset</button><span></span></div>
  <ul class="tlist">${R.slice(a,b+1).map((x,k)=>{const j=a+k;return `<li class="${j<p?'dn':j===p?'cur':''}"><span class="m">${j+1}</span><span>${esc(x.title)}${x.split!==false?' ⏱':''}</span></li>`}).join('')}</ul>`}
 const old=r&&r.ver!==trn.route.ver?'<div class="hint">This run started on an older version of the route; it keeps its own steps.</div>':'';
 let prev=0,grp=null;const rows=cps.map((t,k)=>{const ms=r?r.times[k]:undefined,g=(d.steps.find(x=>x.title===t)||{}).group||'';
  let seg=null;if(ms!=null){seg=ms-prev;prev=ms}const pb=st.pbAt[t],gold=seg!=null&&(st.best[t]==null||seg<st.best[t]);
  const dl=ms!=null&&pb!=null?ms-pb:null,head=g&&g!==grp?`<tr class="tg"><td colspan="3">${esc(g)}</td></tr>`:'';grp=g;
  const right=ms===null?'<span class="sk">skipped</span>':ms!=null?tms(ms):pb!=null?`<span class="sk">${tms(pb)}</span>`:'';
  return head+`<tr class="${k===ci&&r&&!r.end?'cur':''}"><td>${esc(t)}</td><td class="n ${gold?'g':dl==null?'':dl>0?'up':'dn'}">${gold&&ms!=null?'★ ':''}${dl!=null?tdl(dl):''}</td><td class="n">${right}</td></tr>`}).join('');
 $('#train').innerHTML=`<div class="bk"><h3>${esc(d.name||'Route')}</h3><div id="trnclock" class="tclk idle">${tms(tNow(r))}</div>${main}${old}
 ${trnMsg?`<div class="note">${esc(trnMsg)}</div>`:''}<div class="note">Space bar = Done on a keyboard.</div></div>
 <div class="bk"><h3>Timer checkpoints</h3><table class="tspl">${rows}</table><div class="note">★ = your best ever for that stretch; +/− is against your best run.</div></div>
 <div class="bk"><h3>Full route</h3>${d.steps.map((x,k)=>`<div class="tst"><div class="tt">${k+1}. ${esc(x.title)}${x.split!==false?'<i>⏱ checkpoint</i>':''}${x.group?`<i>${esc(x.group)}</i>`:''}</div>${x.detail?`<div class="td">${esc(x.detail)}</div>`:''}</div>`).join('')}
 ${d.notes?`<div class="tst"><div class="tt">Notes</div><div class="tnotes">${esc(d.notes)}</div></div>`:''}
 <div class="ted"><div class="act"><button data-te="open">Edit route</button></div></div><div class="note">Version ${trn.route.ver}, saved ${ago(trn.route.created)}. Every edit is kept as a new version.</div></div>
 <div class="bk thist"><h3>Runs</h3>${st.runs.slice(0,15).map(x=>{const n=x.sp.filter(y=>y.ms!=null).length;return `<div class="bkrow"><span>${x.done?tms(x.total):'reset after '+n+' of '+x.sp.length+' checkpoints'}${st.pb&&x.id===st.pb.id?' <b class="g">best</b>':''}<span class="d">${new Date(x.started*1000).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}</span></span><button data-tv="${x.id}">Hide</button></div>`}).join('')||'<div class="note">No runs yet.</div>'}</div>`;
 tLive()}
async function tWake(on){try{if(on&&!trnLock&&navigator.wakeLock){trnLock=await navigator.wakeLock.request('screen');trnLock.addEventListener('release',()=>{trnLock=null})}if(!on&&trnLock){await trnLock.release();trnLock=null}}catch(e){}}
document.addEventListener('visibilitychange',()=>{const r=tRun();if(document.visibilityState==='visible'&&r&&!r.end)tWake(true)});
async function tSave(r,done){const body={client_id:r.cid,slug:TSLUG,ver:r.ver,started:Math.floor(r.start/1000),splits:r.steps.map((t,k)=>({t,ms:r.times[k]===undefined?null:r.times[k]})),total:done?r.times[r.times.length-1]:null,done};
 const x=await fetch('api/training/run',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});if(!x.ok)throw x.status}
async function tAct(a){let r=tRun();trnMsg='';
 if(a==='start'){const R=trn.route.doc.steps.map(x=>({group:x.group,title:x.title,detail:x.detail,split:x.split!==false}));
  r={cid:(crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random()),ver:trn.route.ver,start:Date.now(),route:R,steps:R.filter(x=>x.split).map(x=>x.title),times:[],pos:0};tSet(r);tWake(true)}
 else if(!r)return;
 else if(a==='next'){if(r.end)return;const ms=Date.now()-r.start,st=r.route[r.pos];if(st&&st.split!==false)r.times.push(ms);r.pos++;
  if(r.pos>=r.route.length){while(r.times.length<r.steps.length)r.times.push(ms);r.end=r.start+ms;tWake(false);tSet(r);return tAct('save')}tSet(r);scrollTo(0,0)}
 else if(a==='back'){if(r.end){delete r.end;tWake(true)}if(r.pos>0){r.pos--;if(r.route[r.pos].split!==false)r.times.pop()}tSet(r)}
 else if(a==='save'){try{await tSave(r,true);tSet(null);trnMsg='Run saved.';await loadTrain();return}catch(e){trnMsg='Not saved yet ('+e+'). Tap Save run to try again.'}}
 else if(a==='reset'){if(!confirm('Reset this run? Checkpoints you reached are saved as an unfinished run, so their times still count.'))return;
  try{if(r.times.some(x=>x!=null))await tSave(r,false);tSet(null);tWake(false);trnMsg='Run reset.';await loadTrain();return}catch(e){trnMsg='Could not save the unfinished run ('+e+'). Try again, or Discard.'}}
 else if(a==='discard'){if(!confirm('Discard this run without saving it?'))return;tSet(null);tWake(false)}
 renderTrain()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-tr]');if(b){b.disabled=true;tAct(b.dataset.tr).finally(()=>{b.disabled=false});return}
 const v=e.target.closest('[data-tv]');if(v){if(!confirm('Hide this run? It stays in the records but no longer counts.'))return;
  fetch('api/training/void',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({id:+v.dataset.tv})}).then(()=>loadTrain())}});
document.addEventListener('keydown',e=>{if(tab!=='train'||trnEd||e.code!=='Space'||e.repeat)return;const a=document.activeElement;if(a&&/INPUT|TEXTAREA|SELECT|BUTTON/.test(a.tagName))return;
 const r=tRun();e.preventDefault();tAct(!r?'start':r.end?'save':'next')});
// editor: a copy of the route; nothing is saved until "Save route", which adds a new version.
function renderTed(){const d=trnEd;$('#train').innerHTML=`<div class="bk ted"><h3>Edit route</h3>
 <label for="ten">Name</label><input type="text" id="ten" data-tn="name" value="${esc(d.name||'')}">
 ${d.steps.map((x,k)=>`<div class="row"><div class="ctl"><b>${k+1}</b><button data-te="up" data-i="${k}" ${k?'':'disabled'} aria-label="Move up">↑</button><button data-te="down" data-i="${k}" ${k<d.steps.length-1?'':'disabled'} aria-label="Move down">↓</button><button data-te="ins" data-i="${k}">+ below</button><button data-te="del" data-i="${k}">Remove</button>
 <label class="ck"><input type="checkbox" data-tf="split" data-i="${k}" ${x.split!==false?'checked':''}> timer checkpoint</label></div>
 <input type="text" placeholder="Group (e.g. Maple Island)" data-tf="group" data-i="${k}" value="${esc(x.group||'')}"><input type="text" placeholder="Step (short)" data-tf="title" data-i="${k}" value="${esc(x.title||'')}">
 <textarea placeholder="Exactly what to do" data-tf="detail" data-i="${k}">${esc(x.detail||'')}</textarea></div>`).join('')}
 <div class="act"><button data-te="ins" data-i="${d.steps.length-1}">+ Add step</button></div>
 <label for="tno">Notes</label><textarea id="tno" data-tn="notes" style="min-height:120px">${esc(d.notes||'')}</textarea>
 <div class="act"><button class="pri" data-te="save">Save route</button><button data-te="cancel">Cancel</button></div><div class="msg" id="temsg"></div>
 <div class="note">Runs compare checkpoints by name: renaming one starts its best times fresh. The last step must be a timer checkpoint.</div></div>`}
document.addEventListener('input',e=>{const t=e.target;if(!trnEd||!t.dataset)return;if(t.dataset.tn)trnEd[t.dataset.tn]=t.value;
 if(t.dataset.tf){const x=trnEd.steps[+t.dataset.i];x[t.dataset.tf]=t.type==='checkbox'?t.checked:t.value}});
document.addEventListener('change',e=>{const t=e.target;if(trnEd&&t.dataset&&t.dataset.tf==='split')trnEd.steps[+t.dataset.i].split=t.checked});
document.addEventListener('click',async e=>{const b=e.target.closest('[data-te]');if(!b)return;const a=b.dataset.te,k=+b.dataset.i,S=trnEd&&trnEd.steps;
 if(a==='open'){trnEd=JSON.parse(JSON.stringify(trn.route.doc));renderTed();return}
 if(a==='cancel'){trnEd=null;renderTrain();return}
 if(a==='up'&&k>0)[S[k-1],S[k]]=[S[k],S[k-1]];else if(a==='down'&&k<S.length-1)[S[k+1],S[k]]=[S[k],S[k+1]];
 else if(a==='ins')S.splice(k+1,0,{group:(S[k]||{}).group||'',title:'',detail:'',split:false});
 else if(a==='del'){if(!confirm('Remove step '+(k+1)+(S[k].title?' ('+S[k].title+')':'')+'?'))return;S.splice(k,1)}
 else if(a==='save'){const m=$('#temsg'),cp=S.filter(x=>x.split!==false).map(x=>x.title.trim());
  if(S.some(x=>!String(x.title||'').trim())){m.className='msg bad';m.textContent='Every step needs a name.';return}
  if(new Set(cp).size!==cp.length){m.className='msg bad';m.textContent='Two checkpoints have the same name; times are matched by name.';return}
  if(!S.length||S[S.length-1].split===false){m.className='msg bad';m.textContent='The last step must be a timer checkpoint.';return}
  b.disabled=true;try{const r=await fetch('api/training/route',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({slug:TSLUG,doc:trnEd})});
   if(!r.ok){const j=await r.json().catch(()=>({}));throw j.error||r.status}trnEd=null;trnMsg='Route saved as a new version.';await loadTrain();renderTrain()}
  catch(x){m.className='msg bad';m.textContent='Not saved: '+x}finally{b.disabled=false}return}
 renderTed()});
"""
pg(old_js, JS)
raw("          if (!cp.length) return J({ error: 'mark at least one checkpoint' }, 400);",
    "          if (!cp.length || !steps[steps.length - 1].split) return J({ error: 'the last step must be a timer checkpoint' }, 400);")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    assert t.count(o) >= 1, o[:60]
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v50.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v50 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
