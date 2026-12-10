"""v37: global hold (manual + automatic on unusable data), exposure on hit cards and pushes, one-off notices from the server.

Input : site/worker/index.js as committed for v36 (git 111c9db, sha256 cf228397..., live version 0afca48f).
Output: site/worker/index.js (v37), site/worker/patch_v37.flat.json.
Hold  : kv 'hold' {on, reason, at} set by Ryan (PIN session, POST /api/hold). Automatic hold whenever the server's Status report
        says the data is not usable (no report for 10 min, no post-patch listings, newest listing over 15 min old, collector not
        answering). gateOpen() checks the hold at send time, so retries and late pushes are rechecked too. GET /api/alert-switch
        now also returns the hold, so the server's switch job keeps mesos.watch alerts paused during a hold.
Expo  : the hit card and the push text say how many of that item Ryan already holds (open flip rows in the ledger) and their cost.
        Display only: no position limit is applied (SOP: a cap needs testing first).
Notice: POST /box/notice (feed secret) sends one push to subscribed phones, at most once per key per 6 h. Not gated by the
        switch: it is a system notice (e.g. "mesos.watch data is back"), never a buy alert.
Run   : python3 -I site/patch_v37.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "cf22839742cd26394c552474325862300cb5fb51fc469a6812e40ffad4a90d14"
src = subprocess.run(["git", "-C", str(ROOT), "show", "111c9db:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v36 code"
s = src
SPEC = {"page": [], "server": []}
enc = lambda t: json.dumps(t)[1:-1]


def sub(text, old, new, where, count=1):
    o, n = (enc(old), enc(new)) if where == "page" else (old, new)
    SPEC[where].append([o, n])
    c = text.count(o)
    assert c == count, f"expected {count} match(es), found {c}: {old[:80]!r}"
    return text.replace(o, n)


# ---------------------------------------------------------------- page
CSS = r"""
/* v37 hold + exposure */
.holdbar{background:#3a1a1a;color:#ffb3ae;border:1px solid var(--bad);border-radius:10px;padding:10px 12px;margin:8px 0;font-size:14px}.holdbar b{color:#fff}
.expo{font-size:13px;color:#f2d98a;margin-top:2px}
.holdctl{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.holdctl input{flex:1;min-width:160px;min-height:44px;font-size:16px}
.holdctl button{min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--line);background:#b23b3b;color:#fff;font-weight:650}.holdctl button.sec{background:transparent;color:var(--txt)}
body.ro .holdctl{display:none!important}
"""
A36 = ".hint{background:#2a2410;border:1px solid #9a7a20;color:#f2d98a;border-radius:10px;padding:8px 10px;font-size:13px;margin:8px 0}\n</style>"
s = sub(s, A36, A36.replace("</style>", CSS + "</style>"), "page")
s = sub(s, '<section id="tab-hits" role="tabpanel" aria-labelledby="tabhits">',
        '<section id="tab-hits" role="tabpanel" aria-labelledby="tabhits"><div id="holdbar" class="holdbar" hidden></div>', "page")
s = sub(s, "${usualHtml(h,p)}</div></div>", "${usualHtml(h,p)}${expH(h)}</div></div>", "page")
s = sub(s, "if(tab==='bank'&&!bankBusy())loadBank()},15000);",
        "if(tab==='bank'&&!bankBusy())loadBank()},15000);setInterval(()=>{loadHold();loadExpo()},60000);loadHold();loadExpo();", "page")
HOLDROW = r"""rows.push(stRow(on?'ok':'warn','Phone alerts',"""
s = sub(s, HOLDROW, r"""{const H=s.site&&s.site.hold;if(H){rows.push(stRow(H.active?'bad':'ok','Global hold',H.active?`<b>ON</b> · nothing is sent while it is on${H.manual?` · set by you ${A(H.manual.at)}${H.manual.reason?': '+esc(H.manual.reason):''}`:''}${H.auto&&H.auto.length?` · automatic: ${esc(H.auto.join('; '))}`:''}`:'Off · alerts follow your on/off button.')+`<div class="holdctl">${H.manual?'<button class="sec" data-hold="off">Release my hold</button>':'<input id="holdwhy" placeholder="Reason (optional)" autocomplete="off"><button data-hold="on">Hold everything</button>'}</div><div class="msg" id="holdmsg"></div>`)}}
 """ + HOLDROW, "page")
JS = r"""
// ---- v37 global hold banner (Hits tab) and exposure line on hit cards.
let expo={};
const nkey=s=>String(s||'').toLowerCase().replace(/-/g,' ').replace(/\s+/g,' ').trim();
async function loadHold(){try{const r=await fetch('api/status',{cache:'no-store'});if(!r.ok)return;const d=await r.json(),H=d.site&&d.site.hold,b=$('#holdbar');if(!b||!H)return;
 b.hidden=!H.active;if(H.active)b.innerHTML=`<b>Hold is on: no alerts will be sent.</b> ${H.manual?'You set it'+(H.manual.reason?': '+esc(H.manual.reason):'')+'. ':''}${H.auto&&H.auto.length?'Automatic: '+esc(H.auto.join('; '))+'. ':''}<a href="#status">Status</a>`}catch(e){}}
async function loadExpo(){try{const r=await fetch('api/ledger',{cache:'no-store'});if(!r.ok)return;const d=await r.json(),m={};
 for(const x of d.rows||[]){if(x.tag!=='flip'||(x.status!=='held'&&x.status!=='listed'))continue;const k=nkey(x.item),e=m[k]||(m[k]={n:0,cost:0});e.n+=x.qty||0;e.cost+=x.cost||0}expo=m}catch(e){}}
function expH(h){const e=expo[nkey(h.name)];return e&&e.n?`<div class="expo">You already hold ${e.n} · ${k2(e.cost)} at cost</div>`:''}
document.addEventListener('click',async e=>{const b=e.target.closest('[data-hold]');if(!b)return;const on=b.dataset.hold==='on',msg=$('#holdmsg');b.disabled=true;
 try{const r=await fetch('api/hold',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({on,reason:on?(($('#holdwhy')||{}).value||'').trim():''})});
  if(r.status===401){msg.className='msg bad';msg.innerHTML='Unlock with your PIN first: <a href="/login">Unlock</a>';return}if(!r.ok)throw r.status;await loadStatus();loadHold()}
 catch(x){msg.className='msg bad';msg.textContent='Not saved ('+x+'). Try again.'}finally{b.disabled=false}});
"""
anchor = "const day=s=>s?String(s).slice(0,10):'';"
s = sub(s, anchor, JS + anchor, "page")

# ---------------------------------------------------------------- server
OLDGATE = "async function gateOpen(env) { const s = await switchState(env); return s.state === 'on' && !!s.ack && s.ack.applied === true && !s.ack.ignored && s.ack.state === 'on' && s.ack.active > 0; }"
s = sub(s, OLDGATE, r"""// v37: the hold is checked at send time (retries and late pushes included). Manual hold = kv 'hold'; automatic hold = the
// server's Status report says the data is not usable. Either one closes the gate whatever the switch says.
async function holdState(env) {
  const m = (await kvGet(env, 'hold')) || { on: false }, st = await kvGet(env, 'tab_status'), t = now(), why = [];
  if (!st || !st.data || t - st.received > 600) why.push(st ? 'the server has not reported for ' + Math.round((t - st.received) / 60) + ' min' : 'no server report yet');
  else {
    const L = st.data.listings || {}, C = st.data.api || {}, co = st.data.collector || {};
    if (!(L.post_patch_rows > 0)) why.push('no listings since the Dec 9 patch');
    else if (!L.newest_seen_at || t - L.newest_seen_at > 900) why.push('newest listing is ' + Math.round((t - (L.newest_seen_at || 0)) / 60) + ' min old');
    if (!(co.service === 'active' && C.last_ok_at && t - C.last_ok_at < 900)) why.push('the collector is not getting answers');
  }
  return { active: !!m.on || why.length > 0, manual: m.on ? { reason: m.reason || '', at: m.at || null } : null, auto: why };
}
async function gateOpen(env) { const s = await switchState(env); if (!(s.state === 'on' && !!s.ack && s.ack.applied === true && !s.ack.ignored && s.ack.state === 'on' && s.ack.active > 0)) return false; return !(await holdState(env)).active; }
// v37: how much of this item Ryan already holds (open flip rows), for the push text. Display only, no limit applied.
async function exposure(env, name) {
  const d = await kvGet(env, 'tab_ledger'), k = String(name || '').toLowerCase().replace(/-/g, ' ').replace(/\s+/g, ' ').trim();
  let n = 0, cost = 0;
  for (const x of ((d && d.data && d.data.rows) || [])) if (x.tag === 'flip' && (x.status === 'held' || x.status === 'listed') && String(x.item || '').toLowerCase().replace(/-/g, ' ').replace(/\s+/g, ' ').trim() === k) { n += x.qty || 0; cost += x.cost || 0; }
  return { n, cost };
}""", "server")
s = sub(s, "    body: ok ? Number(hit.unit_price).toLocaleString('en-US') + ' mesos' + (where ? ' · ' + where : '') + (hit.owner ? ' · ' + hit.owner : '') : String(hit.text || hit.name || '').slice(0, 140) };",
        "    body: ok ? Number(hit.unit_price).toLocaleString('en-US') + ' mesos' + (where ? ' · ' + where : '') + (hit.owner ? ' · ' + hit.owner : '') : String(hit.text || hit.name || '').slice(0, 140) };\n"
        "  if (ok) { const e = await exposure(env, hit.name).catch(() => null); if (e && e.n) payload.body += ' · you hold ' + e.n; }", "server")
s = sub(s, "if (req.method === 'GET' && p === '/api/alert-switch') { const s = await switchState(env); return J({ state: s.state, pressed_at: s.pressed_at, nonce: s.nonce }); }",
        "if (req.method === 'GET' && p === '/api/alert-switch') { const s = await switchState(env); return J({ state: s.state, pressed_at: s.pressed_at, nonce: s.nonce, hold: await holdState(env) }); }", "server")
s = sub(s, "          site: { switch: { state: sw.state, pressed_at: sw.pressed_at }, newest_hit: nh ? nh.at : null, push_subs: ps ? ps.n : 0,",
        "          site: { switch: { state: sw.state, pressed_at: sw.pressed_at }, hold: await holdState(env), newest_hit: nh ? nh.at : null, push_subs: ps ? ps.n : 0,", "server")
s = sub(s, "'/api/scroll/close'];", "'/api/scroll/close', '/api/hold'];", "server")
s = sub(s, "      if (req.method === 'GET' && sub === '/api/status') {", """      if (req.method === 'POST' && sub === '/api/hold') {   // v37: Ryan's manual hold (PIN session, like every write)
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!b || typeof b.on !== 'boolean') return J({ error: 'on must be true or false' }, 400);
        await kvSet(env, 'hold', { on: b.on, reason: b.on && typeof b.reason === 'string' ? b.reason.slice(0, 120) : '', at: now() });
        return J({ ok: true, hold: await holdState(env) });
      }
      if (req.method === 'GET' && sub === '/api/status') {""", "server")
s = sub(s, "feedOk = !!env.FEED_HASH && eq(ah, env.FEED_HASH) && (p === '/box/plays' || p === '/box/status');",
        "feedOk = !!env.FEED_HASH && eq(ah, env.FEED_HASH) && (p === '/box/plays' || p === '/box/status' || p === '/box/notice');", "server")
s = sub(s, "      if (req.method === 'POST' && (p === '/box/plays' || p === '/box/status')) {", r"""      if (req.method === 'POST' && p === '/box/notice') {   // v37: one system notice per key per 6 h; not a buy alert, so not switch-gated
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!b || !/^[a-z0-9_-]{1,40}$/.test(String(b.key || '')) || typeof b.title !== 'string' || typeof b.body !== 'string') return J({ error: 'bad shape' }, 400);
        const last = await kvGet(env, 'notice:' + b.key);
        if (last && now() - last.at < 21600) return J({ ok: true, skipped: 'sent ' + Math.round((now() - last.at) / 60) + ' min ago' });
        await kvSet(env, 'notice:' + b.key, { at: now(), title: b.title.slice(0, 80) });
        if (!env.VAPID_PRIVATE || !env.VAPID_PUBLIC) return J({ ok: true, sent: 0 });
        const subs = (await env.DB.prepare('SELECT endpoint, p256dh, auth FROM push_subs').all()).results;
        const payload = { id: 'notice-' + b.key, at: now(), url: './#' + (String(b.tab || 'status').replace(/[^a-z]/g, '') || 'status'), title: b.title.slice(0, 80), body: b.body.slice(0, 200) };
        const out = await Promise.allSettled(subs.map(x => pushOne(env, x, payload)));
        return J({ ok: true, sent: out.filter(o => o.status === 'fulfilled' && o.value >= 200 && o.value < 300).length, subs: subs.length });
      }
      if (req.method === 'POST' && (p === '/box/plays' || p === '/box/status')) {""", "server")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
flat = SPEC["page"] + SPEC["server"]
t = src
for o, n in flat:
    assert t.count(o) == 1, o[:60]
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v37.flat.json").write_text(json.dumps({"sha": sha, "base": EXPECT, "r": flat}))
print("wrote", OUT, len(s), "chars, sha256", sha)
