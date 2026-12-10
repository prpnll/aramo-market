// Private relay for Ryan's alert-hit page. Phone: /t/<link-token>/ ; box: /box/* with a bearer key.
// Only SHA-256 hashes of the two secrets live here (bindings LINK_HASH, BOX_HASH).
const PAGE = __PAGE__;
const SW = __SW__;
const ICON192 = '__ICON192__', ICON512 = '__ICON512__';
const ICONM192 = '__ICONM192__', ICONM512 = '__ICONM512__';
const APPLE180 = '__APPLE180__';
const ICON_CSS = __ICONCSS_BODY__, ICON_PATH = '__ICONPATH__';   // v33: item icons as one hashed, long-cached, public read-only stylesheet (no data, no auth)   // v18: dedicated 180x180 apple-touch icon (concept 3), new paths so iOS cannot reuse a cached old icon
const MANIFEST = JSON.stringify({ name: 'Alert hits', short_name: 'Alert hits', start_url: './', scope: './', display: 'standalone', background_color: '#101418', theme_color: '#101418', icons: [{ src: 'icon-192.png?v=17', sizes: '192x192', type: 'image/png', purpose: 'any' }, { src: 'icon-512.png?v=17', sizes: '512x512', type: 'image/png', purpose: 'any' }, { src: 'icon-maskable-192.png?v=17', sizes: '192x192', type: 'image/png', purpose: 'maskable' }, { src: 'icon-maskable-512.png?v=17', sizes: '512x512', type: 'image/png', purpose: 'maskable' }], shortcuts: [{ name: 'Ledger', url: './#ledger' }, { name: 'Alerts', url: './#alerts' }] });
const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64u = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const unb64 = (s) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' } });
const NF = () => new Response('not found', { status: 404, headers: { 'x-robots-tag': 'noindex, nofollow' } });
async function sha(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
function eq(a, b) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
const now = () => Math.floor(Date.now() / 1000);
// v13: the mesos.watch map card URL that gateway_relay stores in hits.raw at embeds[0].image.url. Only that one URL leaves raw, and only if it is a plain https URL.
function mapImg(raw) {
  if (!raw || raw[0] !== '{') return null;
  try { const u = JSON.parse(raw)?.embeds?.[0]?.image?.url; if (typeof u !== 'string' || u.length > 2000 || !/^https:\/\/[^\s"'<>\\]+$/.test(u)) return null; const x = new URL(u); return x.protocol === 'https:' ? x.href : null; } catch { return null; }
}


// ---- Push ingest: accepts the Discord webhook body (content / embeds) and turns it into one hit row. Tolerant: mesos.watch's
// exact body is undocumented, so every field is optional and the raw text is kept (hits.raw) so nothing is lost.
const NUMRE = '(\\d{1,3}(?:[,.\\s]\\d{3})+|\\d+(?:\\.\\d+)?)\\s*([kKmM])?';
function plain(t) { return String(t ?? '').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/<a?:\w+:\d+>/g, '').replace(/[*_`~>|]/g, '').replace(/\s+/g, ' ').trim(); }
function toInt(num, suf) {
  let n = parseFloat(String(num).replace(/[,\s]/g, '').replace(/\.(?=\d{3}(\D|$))/g, ''));
  if (!isFinite(n)) return null;
  if (suf) n *= /k/i.test(suf) ? 1e3 : 1e6;
  n = Math.round(n); return n > 0 && n <= 2e9 ? n : null;
}
function parseHook(b, receivedAt) {
  const parts = [], fields = {};
  const add = (t) => { const v = plain(t); if (v) parts.push(v); };
  add(b.content);
  const embs = Array.isArray(b.embeds) ? b.embeds : [];
  let title = '';
  for (const e of embs) {
    if (!title && e.title) title = plain(e.title);
    add(e.title); add(e.description);
    for (const f of (Array.isArray(e.fields) ? e.fields : [])) { const k = plain(f.name).toLowerCase(), v = plain(f.value); if (k) fields[k] = fields[k] ?? v; add(f.name + ': ' + f.value); }
    if (e.footer) add(e.footer.text); if (e.author) add(e.author.name);
  }
  const text = parts.join(' | ');
  const fget = (...ks) => { for (const k of ks) for (const fk of Object.keys(fields)) if (fk.includes(k)) return fields[fk]; return null; };
  // price
  let price = null;
  const pf = fget('price', 'cost', 'listed', 'meso');
  if (pf) { const m = pf.match(new RegExp(NUMRE)); if (m) price = toInt(m[1], m[2]); }
  if (price === null) { const m = text.match(new RegExp(NUMRE + '\\s*(?:mesos?|mesetas?|meso)\\b', 'i')) || text.match(new RegExp('(?:price|for|at|@|listed)\\D{0,12}' + NUMRE, 'i')); if (m) price = toInt(m[1], m[2]); }
  if (price === null) { const m = text.match(/(\d{1,3}(?:,\d{3})+)/); if (m) price = toInt(m[1]); }
  // item name
  let name = fget('item', 'name') || title;
  if (!name) { const m = text.match(/^(?:[^\w]*)(?:alert\W+)?(.{2,80}?)\s+(?:is\s+)?(?:listed|for sale|for|at|@|just|now|sold)\b/i); if (m) name = m[1]; }
  name = plain(name).replace(/^[^\p{L}\p{N}]+/u, '').replace(/\s+(?:deal|alert|hit|found)$/i, '').replace(/^(?:price\s+)?alert[:\s-]+/i, '').slice(0, 120);
  // channel / room / owner / alert id / item id
  let channel = null, room = null;
  let m = text.match(/\bch(?:annel|\.)?\s*#?(\d{1,2})\b[^\d]{0,12}(?:r(?:oom|\.)?|fm)\s*#?(\d{1,2})\b/i) || text.match(/\bch(\d{1,2})r(\d{1,2})\b/i);
  if (m) { channel = +m[1]; room = +m[2]; }
  else { const c = text.match(/\bch(?:annel|\.)?\s*#?(\d{1,2})\b/i), r = text.match(/\b(?:room|fm)\s*#?(\d{1,2})\b/i); if (c) channel = +c[1]; if (r) room = +r[1]; }
  let owner = fget('seller', 'owner', 'shop', 'ign', 'player');
  if (!owner) { const o = text.match(/\b(?:seller|owner|shop|by|ign)\b\s*:?\s*([^\s|,·]{2,24})/i); if (o) owner = o[1]; }
  const aid = (text.match(/\balert\s*(?:id)?\s*#?:?\s*(\d{3,7})\b/i) || [])[1];
  const iid = (text.match(/\bitem\s*(?:id)?\s*#:?\s*(\d{5,9})\b/i) || [])[1];
  const url = (embs.find(e => e.url) || {}).url || null;
  const ok = !!(name && price);
  const key = text + '|' + receivedAt;
  return { ok, name: name || (text.slice(0, 60) || 'unparsed alert'), unit_price: price ?? 0, channel, room, owner: owner ? plain(owner).slice(0, 40) : null,
           alert_id: aid ? +aid : null, item_id: iid ? +iid : null, raw: JSON.stringify(b).slice(0, 3000), text: text.slice(0, 300), url, key };
}
async function ingestHook(req, env, ctx) {
  let b; try { const t = await req.text(); if (t.length > 100000) return new Response('too large', { status: 413 }); b = JSON.parse(t); } catch { return new Response('{"message":"Invalid JSON"}', { status: 400, headers: { 'content-type': 'application/json' } }); }
  if (!b || typeof b !== 'object') return new Response('{"message":"Invalid JSON"}', { status: 400, headers: { 'content-type': 'application/json' } });
  if (!b.content && !(Array.isArray(b.embeds) && b.embeds.length)) return new Response('{"message":"Cannot send an empty message","code":50006}', { status: 400, headers: { 'content-type': 'application/json' } });
  const at = now(), h = parseHook(b, at), id = 'w' + (await sha(h.key)).slice(0, 15);
  const dup = h.ok ? await env.DB.prepare(`SELECT id FROM hits WHERE name=? AND unit_price=? AND ABS(at-?)<=120 AND (channel IS ? OR ? IS NULL) LIMIT 1`).bind(h.name, h.unit_price, at, h.channel, h.channel).first() : null;
  if (!dup) { const ins = await env.DB.prepare(`INSERT OR IGNORE INTO hits (id, at, alert_id, item_id, name, label, alert_label, cap, unit_price, channel, room, owner, status, fixture, created, raw, src)
    VALUES (?,?,?,?,?,NULL,NULL,NULL,?,?,?,?,?,0,?,?,?)`).bind(id, at, h.alert_id, h.item_id, h.name, h.unit_price, h.channel, h.room, h.owner, h.ok ? 'sent' : 'unparsed', at, h.raw, 'hook').run();
    if (ins.meta.changes && ctx) ctx.waitUntil(pushAll(env, { id, at, name: h.name, unit_price: h.unit_price, channel: h.channel, room: h.room, owner: h.owner, status: h.ok ? 'sent' : 'unparsed', text: h.text })); }
  return new Response(null, { status: 204 });
}

// ---- Web Push (RFC 8030 + VAPID RFC 8292 + aes128gcm RFC 8188/8291), WebCrypto only. VAPID private key lives in the VAPID_PRIVATE secret binding.
let _vkey;
async function vapidJwt(env, endpoint) {
  _vkey = _vkey || await crypto.subtle.importKey('jwk', JSON.parse(env.VAPID_PRIVATE), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const enc = (o) => b64u(new TextEncoder().encode(JSON.stringify(o)));
  const head = enc({ typ: 'JWT', alg: 'ES256' }), body = enc({ aud: new URL(endpoint).origin, exp: now() + 12 * 3600, sub: 'mailto:ryan.maple.alerts@example.com' });
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, _vkey, new TextEncoder().encode(head + '.' + body));
  return head + '.' + body + '.' + b64u(sig);
}
async function hkdf(ikm, salt, info, len) {
  const k = await crypto.subtle.importKey('raw', ikm, 'HKDF', false, ['deriveBits']);
  return new Uint8Array(await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt, info }, k, len * 8));
}
const cat = (...a) => { const o = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of a) { o.set(x, i); i += x.length; } return o; };
async function encryptPayload(sub, text) {
  const ua = unb64u(sub.p256dh), auth = unb64u(sub.auth);
  const eph = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const asPub = new Uint8Array(await crypto.subtle.exportKey('raw', eph.publicKey));
  const uaKey = await crypto.subtle.importKey('raw', ua, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const secret = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: uaKey }, eph.privateKey, 256));
  const ikm = await hkdf(secret, auth, cat(new TextEncoder().encode('WebPush: info\0'), ua, asPub), 32);
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const cek = await hkdf(ikm, salt, new TextEncoder().encode('Content-Encoding: aes128gcm\0'), 16);
  const nonce = await hkdf(ikm, salt, new TextEncoder().encode('Content-Encoding: nonce\0'), 12);
  const key = await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['encrypt']);
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, key, cat(new TextEncoder().encode(text), new Uint8Array([2]))));
  return cat(salt, new Uint8Array([0, 0, 0x10, 0]), new Uint8Array([65]), asPub, ct);
}
async function pushOne(env, sub, payload) {
  const body = await encryptPayload(sub, JSON.stringify(payload));
  const r = await fetch(sub.endpoint, { method: 'POST', body, headers: { 'content-encoding': 'aes128gcm', 'content-type': 'application/octet-stream', ttl: '600', urgency: 'high',
    authorization: 'vapid t=' + await vapidJwt(env, sub.endpoint) + ', k=' + env.VAPID_PUBLIC } });
  if (r.status === 404 || r.status === 410) await env.DB.prepare('DELETE FROM push_subs WHERE endpoint=?').bind(sub.endpoint).run();
  return r.status;
}
// Master alert switch. Desired state lives in D1 kv('switch'); only a page press (link-token) writes it. The Market Operator's runner reads it
// with GET /api/alert-switch and reports what it applied with POST /api/alert-switch/ack (kv('ack')). Push gate: open only when the state is ON
// AND the runner has acked THIS press with at least one alert active.
async function kvGet(env, k) { const r = await env.DB.prepare('SELECT v FROM kv WHERE k=?').bind(k).first(); try { return r ? JSON.parse(r.v) : null; } catch { return null; } }
async function kvSet(env, k, o) { await env.DB.prepare('INSERT INTO kv (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v=excluded.v').bind(k, JSON.stringify(o)).run(); }
async function switchState(env) {
  const sw = (await kvGet(env, 'switch')) || { state: 'off', pressed_at: 0, nonce: 'init' }, ack = await kvGet(env, 'ack');
  return { state: sw.state, pressed_at: sw.pressed_at, nonce: sw.nonce, ack: ack && ack.nonce === sw.nonce ? ack : null, last_ack: ack, ...(await pinInfo(env)) };
}

// ---- Ryan's PIN gates ON. Only a salted PBKDF2 hash lives in D1 (kv 'pin'). OFF needs no PIN. 5 wrong tries lock ON for 15 min.
const PIN_ITER = 100000, PIN_MAX_FAILS = 5, PIN_LOCK_S = 900;
const pinOk = (p) => typeof p === 'string' && /^[0-9]{6,12}$/.test(p);
async function pbkdf2(pin, salt, iter) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pin), 'PBKDF2', false, ['deriveBits']);
  return b64u(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: iter }, k, 256));
}
async function pinCheck(env, pin) {
  const rec = await kvGet(env, 'pin');
  if (!rec) return { status: 'no_pin' };
  const t = now();
  if (rec.locked_until && rec.locked_until > t) return { status: 'locked', retry_in_s: rec.locked_until - t };
  const h = pinOk(pin) ? await pbkdf2(pin, unb64u(rec.salt), rec.iter) : '';
  if (h && eq(h, rec.hash)) { if (rec.fails) await kvSet(env, 'pin', { ...rec, fails: 0, locked_until: 0 }); return { status: 'ok' }; }
  const fails = (rec.fails || 0) + 1, locked = fails >= PIN_MAX_FAILS;
  await kvSet(env, 'pin', { ...rec, fails: locked ? 0 : fails, locked_until: locked ? t + PIN_LOCK_S : 0 });
  return locked ? { status: 'locked', retry_in_s: PIN_LOCK_S } : { status: 'wrong', tries_left: PIN_MAX_FAILS - fails };
}
async function pinInfo(env) { const rec = await kvGet(env, 'pin'); const t = now(); return { pin_set: !!rec, pin_locked_until: rec && rec.locked_until > t ? rec.locked_until : 0 }; }
async function gateOpen(env) { const s = await switchState(env); return s.state === 'on' && !!s.ack && s.ack.applied === true && !s.ack.ignored && s.ack.state === 'on' && s.ack.active > 0; }
async function pushAll(env, hit) {
  if (!env.VAPID_PRIVATE || !env.VAPID_PUBLIC) return [];
  if (!(await gateOpen(env))) return ['gated'];
  const subs = (await env.DB.prepare('SELECT endpoint, p256dh, auth FROM push_subs').all()).results;
  if (!subs.length) return [];
  const ok = hit.status === 'sent' && hit.unit_price > 0;
  const where = [hit.channel ? 'ch' + hit.channel : null, hit.room ? 'r' + hit.room : null].filter(Boolean).join('');
  const payload = { id: hit.id, at: hit.at, url: './#hit-' + hit.id,
    title: ok ? hit.name : 'Alert (could not read it)',
    body: ok ? Number(hit.unit_price).toLocaleString('en-US') + ' mesos' + (where ? ' · ' + where : '') + (hit.owner ? ' · ' + hit.owner : '') : String(hit.text || hit.name || '').slice(0, 140) };
  const out = await Promise.allSettled(subs.map(s => pushOne(env, s, payload)));
  await env.DB.prepare('UPDATE hits SET pushed=? WHERE id=?').bind(now(), hit.id).run();
  return out.map(o => o.status === 'fulfilled' ? o.value : 'err');
}

// ---- Root login (v11; IPv6 counted per /64): the bare URL asks for Ryan's PIN once, then sets a 1-year HttpOnly session cookie. Same PBKDF2 hash record as the ON gate (kv 'pin'),
// but its own wrong-try counters: 5 wrong per IP -> 15 min lock; 20 wrong across all IPs per 15 min -> login locked for the rest of the window.
// The session never turns the switch ON: that still asks for the PIN again. Changing the PIN signs every session out (the MAC covers the PIN salt).
const COOKIE = '__Host-ms', SESS_S = 365 * 86400, LG_IP_MAX = 5, LG_GLOBAL_MAX = 20, LG_LOCK_S = 900;
const ROOT_OPEN = ['/sw.js', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/icon-maskable-192.png', '/icon-maskable-512.png', '/apple-touch-icon.png', '/apple-touch-icon-v17.png'];   // no data in these; the manifest fetch carries no cookie
const ROOT_AUTH = ['/', '/api/me', '/api/vapid', '/api/subscribe', '/api/unsubscribe', '/api/testpush', '/api/pin', '/api/switch', '/api/hits', '/api/ledger', '/api/alerts', '/api/tap', '/api/manual', '/api/manual/undo', '/api/shop'];
let _sc = { t: 0, key: null, salt: null };
async function sessInfo(env) {
  const t = now();
  if (_sc.key && t - _sc.t < 30) return _sc;
  let k = await kvGet(env, 'sess_key');
  if (!k) { await env.DB.prepare('INSERT OR IGNORE INTO kv (k, v) VALUES (?, ?)').bind('sess_key', JSON.stringify({ key: b64u(crypto.getRandomValues(new Uint8Array(32))) })).run(); k = await kvGet(env, 'sess_key'); }
  const pin = await kvGet(env, 'pin');
  _sc = { t, key: k && k.key, salt: pin ? pin.salt : null };
  return _sc;
}
async function mac(info, body) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(info.key + '|' + (info.salt || '')), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64u(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(body)));
}
async function hasSession(req, env) {
  const c = (req.headers.get('cookie') || '').split(/;\s*/).find(x => x.startsWith(COOKIE + '='));
  if (!c) return false;
  const [exp, rnd, sig] = c.slice(COOKIE.length + 1).split('.');
  if (!exp || !rnd || !sig || !(+exp > now())) return false;
  const info = await sessInfo(env);
  if (!info.key || !info.salt) return false;       // no PIN set -> no sessions can exist
  return eq(await mac(info, exp + '.' + rnd), sig);
}
const LOGIN_HTML = (msg, pinSet) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer"><link rel="apple-touch-icon" href="/apple-touch-icon-v17.png">
<title>Sign in</title><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#101418;color:#e8edf2;font:16px system-ui,sans-serif}
form,.box{width:min(320px,88vw);display:grid;gap:12px}input,button{font:inherit;padding:12px;border-radius:10px;border:1px solid #33404d;background:#18202a;color:inherit}button{background:#2d6cdf;border-color:#2d6cdf;font-weight:600}.m{color:#ff9d8a;min-height:1.2em;font-size:14px}.n{color:#9fb0c0;font-size:14px}</style></head><body>
${pinSet ? `<form method="post" action="/login"><div>Enter your PIN</div><input name="pin" type="password" inputmode="numeric" pattern="[0-9]*" autocomplete="current-password" autofocus required><div class="m">${msg}</div><button type="submit">Sign in</button></form>`
  : `<div class="box"><div>No PIN has been set yet.</div><div class="n">Open your private link once, tap the alerts switch, choose "Set your PIN", then come back here.</div></div>`}</body></html>`;
async function loginPage(env, status, msg) {
  const pin = await kvGet(env, 'pin');
  return new Response(LOGIN_HTML(msg || '', !!pin), { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer' } });
}
// Login lockout key: IPv4 as-is; IPv6 collapsed to its /64 (first 4 hextets, '::' expanded, leading zeros dropped, lower case) + ':'.
function ipPrefix64(raw) {
  const ip = String(raw).trim().toLowerCase().replace(/%.*$/, '');
  if (!ip.includes(':') || ip.includes('.')) return ip.slice(0, 64);          // IPv4, IPv4-mapped tail, or 'unknown'
  const [a, b] = ip.split('::');
  const head = a ? a.split(':') : [], tail = b ? b.split(':') : [];
  const full = b === undefined ? head : [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill('0'), ...tail];
  if (full.length < 4) return ip.slice(0, 64);
  return full.slice(0, 4).map(h => h.replace(/^0+(?=.)/, '')).join(':') + ':';
}
const SIGNED_IN_HTML = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">
<meta http-equiv="refresh" content="0;url=/"><title>Signed in</title><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#101418;color:#e8edf2;font:16px system-ui,sans-serif}a{color:#8fb4ff}</style>
<script>location.replace('/')</script></head><body><div>Signed in. <a href="/">Continue</a></div></body></html>`;
async function doLogin(req, env) {
  const ip = ipPrefix64(req.headers.get('cf-connecting-ip') || 'unknown'), t = now(), ik = 'lg:' + ip, gk = 'lg:*';
  const rec = await kvGet(env, 'pin');
  if (!rec) return loginPage(env, 200);
  const ir = (await kvGet(env, ik)) || { fails: 0, until: 0 }, gr = (await kvGet(env, gk)) || { fails: 0, until: 0, start: t };
  const lockedFor = Math.max(ir.until > t ? ir.until - t : 0, gr.until > t ? gr.until - t : 0);
  if (lockedFor) return loginPage(env, 429, `Too many tries. Try again in ${Math.ceil(lockedFor / 60)} min.`);
  let pin = ''; try { pin = String((await req.formData()).get('pin') || ''); } catch {}
  const h = pinOk(pin) ? await pbkdf2(pin, unb64u(rec.salt), rec.iter) : '';
  if (h && eq(h, rec.hash)) {
    await kvSet(env, ik, { fails: 0, until: 0 });
    const info = await sessInfo(env), exp = t + SESS_S, rnd = b64u(crypto.getRandomValues(new Uint8Array(12)));
    // 200 page (not a bare 303): Safari can drop a Set-Cookie carried on a redirect response, so the cookie rides on a 200 and the page then moves to /.
    return new Response(SIGNED_IN_HTML, { status: 200, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer',
      'set-cookie': `${COOKIE}=${exp}.${rnd}.${await mac(info, exp + '.' + rnd)}; Path=/; Max-Age=${SESS_S}; HttpOnly; Secure; SameSite=Lax` } });
  }
  const f = ir.fails + 1; await kvSet(env, ik, f >= LG_IP_MAX ? { fails: 0, until: t + LG_LOCK_S } : { fails: f, until: 0 });
  const g = t - (gr.start || 0) > LG_LOCK_S ? { fails: 1, until: 0, start: t } : { fails: gr.fails + 1, until: 0, start: gr.start || t };
  if (g.fails >= LG_GLOBAL_MAX) { g.until = g.start + LG_LOCK_S; g.fails = 0; g.start = g.until; }
  await kvSet(env, gk, g);
  return loginPage(env, 403, f >= LG_IP_MAX ? 'Too many tries. Locked for 15 min.' : `Wrong PIN. ${LG_IP_MAX - f} tries left.`);
}

// ---- v14 manual ledger entries (Ryan's own buys/sales/list prices/notes/cash). Page side behind the same auth as api/ledger;
// the box bridge claims due entries (after the undo window) and hands them to ledger_add.py with --ref manual-<id>.
const MANUAL_UNDO_S = 90, MANUAL_KINDS = ['buy', 'sell', 'list_price', 'note', 'cash'];
const MCOLS = 'id, client_id, kind, item, ledger_line, qty, price, tag, status, fee, note, amount, list_price, entry_time, created, apply_after, state, claimed_at, result_ok, result_text, done_at';
function berlinNow() { const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map(x => [x.type, x.value])); return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}`; }
function manualCheck(b) {
  const e = {}, pint = (v, max) => Number.isInteger(v) && v > 0 && v <= max;
  if (!b || typeof b !== 'object') return { err: 'bad json' };
  e.client_id = String(b.client_id || ''); if (!/^[A-Za-z0-9_-]{8,64}$/.test(e.client_id)) return { err: 'client_id required' };
  e.kind = b.kind; if (!MANUAL_KINDS.includes(e.kind)) return { err: 'bad kind' };
  const txt = (v, n) => v === undefined || v === null ? null : String(v).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n) || null;
  e.item = txt(b.item, 120); e.note = txt(b.note, 200);
  e.qty = null; e.price = null; e.tag = null; e.status = null; e.fee = null; e.amount = null; e.ledger_line = null; e.list_price = null;
  if (b.entry_time !== undefined && b.entry_time !== null && b.entry_time !== '') { if (!/^20\d\d-[01]\d-[0-3]\d [0-2]\d:[0-5]\d$/.test(String(b.entry_time))) return { err: 'entry_time must be YYYY-MM-DD HH:MM' }; e.entry_time = String(b.entry_time); }
  else e.entry_time = berlinNow();
  if (['sell', 'list_price', 'note'].includes(e.kind)) { if (!pint(b.ledger_line, 1e6) || b.ledger_line < 2) return { err: 'ledger_line required' }; e.ledger_line = b.ledger_line; if (!e.item) return { err: 'item required' }; }
  if (e.kind === 'buy') {
    if (!e.item) return { err: 'item required' };
    if (!pint(b.qty, 9999) || !pint(b.price, 2e9)) return { err: 'bad price/qty' };
    if (!['flip', 'personal'].includes(b.tag)) return { err: 'tag must be flip or personal' };
    if (!['OPEN', 'LISTED'].includes(b.status || 'OPEN')) return { err: 'bad status' };
    if (b.list_price !== undefined && b.list_price !== null && !pint(b.list_price, 2e9)) return { err: 'bad list price' };
    Object.assign(e, { qty: b.qty, price: b.price, tag: b.tag, status: b.status || 'OPEN', list_price: b.list_price ?? null });
  }
  if (e.kind === 'sell') { if (!pint(b.qty, 9999) || !pint(b.price, 2e9)) return { err: 'bad price/qty' }; if (![3, 5].includes(b.fee ?? 3)) return { err: 'fee must be 3 or 5' }; Object.assign(e, { qty: b.qty, price: b.price, fee: b.fee ?? 3 }); }
  if (e.kind === 'list_price') { if (!pint(b.price, 2e9)) return { err: 'bad price' }; e.price = b.price; }
  if (e.kind === 'note' && !e.note) return { err: 'note required' };
  if (e.kind === 'cash') { if (!Number.isInteger(b.amount) || b.amount < 0 || b.amount > 1e12) return { err: 'bad amount' }; e.amount = b.amount; }
  return { e };
}

// ---- v15 Set up shop: a model snapshot pushed by the box (dr eggbot's price model). The site does no pricing math.
function shopFeedCheck(b) {
  if (!b || typeof b !== 'object' || Array.isArray(b)) return { err: 'body must be an object' };
  if (typeof b.as_of !== 'string' || !b.as_of.trim() || b.as_of.length > 40 || !isFinite(Date.parse(b.as_of))) return { err: 'as_of must be an ISO date-time string' };
  if (!Array.isArray(b.rows) || b.rows.length > 500) return { err: 'rows must be an array of at most 500' };
  const int = (v, k, i) => { if (v === undefined || v === null) return null; if (typeof v !== 'number' || !isFinite(v) || Math.abs(v) > 1e13) throw `rows[${i}].${k} must be a number or null`; return Math.round(v); };
  const str = (v, k, i, n) => { if (v === undefined || v === null || v === '') return null; if (typeof v !== 'string' && typeof v !== 'number') throw `rows[${i}].${k} must be a string, number or null`; return String(v).slice(0, n); };
  try {
    const rows = b.rows.map((r, i) => {
      if (!r || typeof r !== 'object') throw `rows[${i}] must be an object`;
      if (typeof r.name !== 'string' || !r.name.trim() || r.name.length > 120) throw `rows[${i}].name required (1-120 chars)`;
      const qty = int(r.qty, 'qty', i); if (qty === null || qty < 0 || qty > 1e6) throw `rows[${i}].qty must be 0..1000000`;
      if (r.action !== undefined && r.action !== null && !['list', 'hold'].includes(r.action)) throw `rows[${i}].action must be list, hold or null`;
      const lp = int(r.list_price, 'list_price', i); if (lp !== null && lp <= 0) throw `rows[${i}].list_price must be > 0 or null`;
      return { item_id: int(r.item_id, 'item_id', i), name: r.name.trim(), qty, avg_buy: int(r.avg_buy, 'avg_buy', i), list_price: lp,
        profit_unit: int(r.profit_unit, 'profit_unit', i), profit_total: int(r.profit_total, 'profit_total', i),
        trend_7d: typeof r.trend_7d === 'number' ? (isFinite(r.trend_7d) ? r.trend_7d : null) : str(r.trend_7d, 'trend_7d', i, 40),
        action: r.action ?? null, confidence: str(r.confidence, 'confidence', i, 40), source: str(r.source, 'source', i, 80) };
    });
    return { feed: { as_of: b.as_of.trim(), rows } };
  } catch (e) { return { err: String(e) }; }
}

// v31: "complete readability with no editability". Every response carries X-Robots-Tag; reads are open; every write needs the PIN session.
const ROBOTS = 'noindex, nofollow';
export default {
  async fetch(req, env, ctx) {
    const r = await handle(req, env, ctx);
    if (r.status === 101 || r.webSocket) return r;
    const out = new Response(r.body, r); out.headers.set('x-robots-tag', ROBOTS); return out;
  },
};
async function handle(req, env, ctx) {
  {
    const u = new URL(req.url), p = u.pathname;
    if (p === '/robots.txt' && (req.method === 'GET' || req.method === 'HEAD')) return new Response('User-agent: *\nDisallow: /\n', { headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
    if (p === ICON_PATH && (req.method === 'GET' || req.method === 'HEAD')) return new Response(req.method === 'HEAD' ? null : ICON_CSS, { headers: { 'content-type': 'text/css; charset=utf-8', 'cache-control': 'public, max-age=31536000, immutable' } });
    if (p === '/login' && req.method === 'GET') return loginPage(env, 200);
    const hk = p.match(/^\/hook\/([A-Za-z0-9_-]{20,128})\/?$/) || p.match(/^\/api\/webhooks\/\d{1,25}\/([A-Za-z0-9_-]{20,128})\/?$/);
    if (hk) {
      if (!env.INGEST_HASH || !eq(await sha(hk[1]), env.INGEST_HASH)) return new Response('{"message":"Unknown Webhook","code":10015}', { status: 404, headers: { 'content-type': 'application/json' } });
      if (req.method !== 'POST') return new Response('{"message":"Method not allowed"}', { status: 405, headers: { 'content-type': 'application/json' } });
      return ingestHook(req, env, ctx);
    }
    const m = p.match(/^\/t\/([A-Za-z0-9_-]{20,128})(\/.*)?$/);
    if (p === '/login' && req.method === 'POST') return doLogin(req, env);
    if (p === '/logout' && req.method === 'POST') return new Response(null, { status: 303, headers: { location: '/', 'set-cookie': `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` } });
    const rootRoute = !m && (ROOT_OPEN.includes(p) || ROOT_AUTH.includes(p));
    if (m || rootRoute) {
      let sub;
      if (m) { if (!eq(await sha(m[1]), env.LINK_HASH)) return NF(); sub = m[2] || '/'; }
      else {
        sub = p;
      }
      // v31: reads (GET/HEAD) open to anyone at the root and the token path; any other method needs the PIN session cookie.
      const isRead = req.method === 'GET' || req.method === 'HEAD';
      const authed = (!isRead || sub === '/api/me') ? await hasSession(req, env) : false;
      if (!isRead && !authed) return J({ error: 'login_required' }, 401);
      if (req.method === 'GET' && sub === '/api/me') return J({ unlocked: authed });
      if (req.method === 'GET' && sub === '/') return new Response(PAGE, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer' } });
      if (req.method === 'GET' && sub === '/sw.js') return new Response(SW, { headers: { 'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-cache', 'service-worker-allowed': u.pathname.replace(/sw\.js$/, '') } });
      if (req.method === 'GET' && sub === '/manifest.webmanifest') return new Response(MANIFEST, { headers: { 'content-type': 'application/manifest+json', 'cache-control': 'no-cache' } });
      if (req.method === 'GET' && ['/apple-touch-icon.png', '/apple-touch-icon-v17.png'].includes(sub)) return new Response(unb64(APPLE180), { headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=3600' } });
      if (req.method === 'GET' && ['/icon-192.png', '/icon-512.png', '/icon-maskable-192.png', '/icon-maskable-512.png'].includes(sub)) return new Response(unb64({ '/icon-192.png': ICON192, '/icon-512.png': ICON512, '/icon-maskable-192.png': ICONM192, '/icon-maskable-512.png': ICONM512 }[sub]), { headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=3600' } });
      if (req.method === 'GET' && sub === '/api/vapid') return J({ key: env.VAPID_PUBLIC || null });
      if (req.method === 'POST' && sub === '/api/subscribe') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const s = b.subscription || {}, k = s.keys || {};
        if (!/^https:\/\//.test(s.endpoint || '') || !k.p256dh || !k.auth) return J({ error: 'bad subscription' }, 400);
        await env.DB.prepare('INSERT INTO push_subs (endpoint, p256dh, auth, ua, created) VALUES (?,?,?,?,?) ON CONFLICT(endpoint) DO UPDATE SET p256dh=excluded.p256dh, auth=excluded.auth, ua=excluded.ua').bind(s.endpoint, k.p256dh, k.auth, (req.headers.get('user-agent') || '').slice(0, 160), now()).run();
        return J({ ok: true });
      }
      if (req.method === 'POST' && sub === '/api/unsubscribe') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        await env.DB.prepare('DELETE FROM push_subs WHERE endpoint=?').bind(String(b.endpoint || '')).run();
        return J({ ok: true });
      }
      if (req.method === 'POST' && sub === '/api/testpush') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const s = await env.DB.prepare('SELECT endpoint, p256dh, auth FROM push_subs WHERE endpoint=?').bind(String(b.endpoint || '')).first();
        if (!s) return J({ error: 'not subscribed' }, 404);
        const st = await pushOne(env, s, { id: 'test', at: now(), title: 'Alerts are on', body: 'Push test: new alert hits will look like this.', url: './' });
        return J({ ok: st >= 200 && st < 300, status: st });
      }
      if (req.method === 'POST' && sub === '/api/pin') {
        // Set the first PIN (only while none exists) or change it (needs the old PIN). Never touches the switch state.
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!pinOk(b.pin)) return J({ error: 'PIN must be 6 to 12 digits' }, 400);
        const rec = await kvGet(env, 'pin');
        if (rec) { const pc = await pinCheck(env, b.old_pin); if (pc.status !== 'ok') return J({ error: 'old_pin_' + pc.status, ...(pc.tries_left !== undefined ? { tries_left: pc.tries_left } : {}), ...(pc.retry_in_s ? { retry_in_s: pc.retry_in_s } : {}) }, 403); }
        const salt = crypto.getRandomValues(new Uint8Array(16));
        await kvSet(env, 'pin', { salt: b64u(salt), hash: await pbkdf2(b.pin, salt, PIN_ITER), iter: PIN_ITER, fails: 0, locked_until: 0, set_at: now() });
        return J({ ok: true, changed: !!rec });
      }
      if (req.method === 'POST' && sub === '/api/switch') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!['on', 'off'].includes(b.state)) return J({ error: 'bad state' }, 400);
        if (b.state === 'on') {
          const pc = await pinCheck(env, b.pin);
          if (pc.status !== 'ok') return J({ error: 'pin_required', reason: pc.status, ...(pc.tries_left !== undefined ? { tries_left: pc.tries_left } : {}), ...(pc.retry_in_s ? { retry_in_s: pc.retry_in_s } : {}) }, 403);
        }
        const nonce = [...crypto.getRandomValues(new Uint8Array(12))].map(x => x.toString(16).padStart(2, '0')).join('');
        await kvSet(env, 'switch', { state: b.state, pressed_at: now(), nonce });
        return J({ ok: true, ...(await switchState(env)) });
      }
      if (req.method === 'GET' && sub === '/api/hits') {
        const rs = await env.DB.prepare(
          `SELECT h.*, t.id AS tap_id, t.action, t.price AS tap_price, t.qty AS tap_qty, t.result_ok, t.result_text
           FROM hits h LEFT JOIN taps t ON t.hit_id = h.id ORDER BY h.at DESC LIMIT 80`).all();
        const hits = rs.results.map(r => ({
          id: r.id, at: r.at, alert_id: r.alert_id, item_id: r.item_id, name: r.name, label: r.label, alert_label: r.alert_label,
          cap: r.cap, unit_price: r.unit_price, shop_price: r.shop_price ?? null, shop_qty: r.shop_qty ?? null, channel: r.channel, room: r.room, owner: r.owner, status: r.status, fixture: !!r.fixture, src: r.src ?? null, raw_text: r.src === 'hook' && r.status === 'unparsed' ? String(r.raw || '').slice(0, 400) : null,
          map_img: mapImg(r.raw),
          tap: r.tap_id ? { id: r.tap_id, action: r.action, price: r.tap_price, qty: r.tap_qty, result_ok: r.result_ok, result_text: r.result_text } : null }));
        return J({ now: now(), hits, sw: await switchState(env) });
      }
      // ---- read-only Ledger / Alerts tabs: data pushed by the box (tabs_sync.py) into kv; same link-token auth as /api/hits.
      if (req.method === 'GET' && sub === '/api/ledger') {
        const d = await kvGet(env, 'tab_ledger');
        return J({ now: now(), synced_at: d ? d.synced_at : null, ...(d ? d.data : { rows: [], summary: null }) });
      }
      if (req.method === 'GET' && sub === '/api/alerts') {
        const d = await kvGet(env, 'tab_alerts');
        const since = now() - 7 * 86400;
        const rs = await env.DB.prepare(`SELECT h.alert_id AS alert_id, COUNT(*) AS n, SUM(CASE WHEN t.action='bought' THEN 1 ELSE 0 END) AS bought, SUM(CASE WHEN t.action='ignored' THEN 1 ELSE 0 END) AS ignored,
          SUM(CASE WHEN t.action='missed' THEN 1 ELSE 0 END) AS missed FROM hits h LEFT JOIN taps t ON t.hit_id = h.id
          WHERE h.at >= ? AND h.fixture = 0 AND h.name NOT LIKE 'TEST%' GROUP BY h.alert_id`).bind(since).all();
        const stats = {}; let unattributed = 0, total = 0;
        for (const r of rs.results) { total += r.n; if (r.alert_id === null || r.alert_id === undefined) unattributed += r.n; else stats[r.alert_id] = { hits: r.n, bought: r.bought || 0, ignored: r.ignored || 0, missed: r.missed || 0 }; }
        return J({ now: now(), synced_at: d ? d.synced_at : null, ...(d ? d.data : { alerts: [], plan: null, operator: null }), hit_stats: stats, hits_7d_total: total, hits_7d_unattributed: unattributed, sw: await switchState(env) });
      }
      if (req.method === 'POST' && sub === '/api/tap') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const action = b.action, hit = String(b.hit_id || '');
        if (!['bought', 'missed', 'ignored'].includes(action)) return J({ error: 'bad action' }, 400);
        let price = null, qty = null;
        if (action === 'bought') {
          price = Number(b.price); qty = Number(b.qty);
          if (!Number.isInteger(price) || price <= 0 || price > 2e9 || !Number.isInteger(qty) || qty < 1 || qty > 9999) return J({ error: 'bad price/qty' }, 400);
        }
        const h = await env.DB.prepare('SELECT id FROM hits WHERE id=?').bind(hit).first();
        if (!h) return J({ error: 'unknown hit' }, 404);
        const r = await env.DB.prepare('INSERT OR IGNORE INTO taps (hit_id, action, price, qty, ts) VALUES (?,?,?,?,?)').bind(hit, action, price, qty, now()).run();
        if (!r.meta.changes) return J({ error: 'already decided' }, 409);
        return J({ ok: true });
      }
      if (req.method === 'POST' && sub === '/api/manual') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const c = manualCheck(b); if (c.err) return J({ error: c.err }, 400);
        const e = c.e, t = now();
        await env.DB.prepare(`INSERT OR IGNORE INTO manual_entries (client_id, kind, item, ledger_line, qty, price, tag, status, fee, note, amount, list_price, entry_time, created, apply_after, state) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'pending')`)
          .bind(e.client_id, e.kind, e.item, e.ledger_line, e.qty, e.price, e.tag, e.status, e.fee, e.note, e.amount, e.list_price, e.entry_time, t, t + MANUAL_UNDO_S).run();
        const r = await env.DB.prepare(`SELECT ${MCOLS} FROM manual_entries WHERE client_id=?`).bind(e.client_id).first();
        return J({ ok: true, id: r.id, state: r.state, apply_after: r.apply_after, now: now(), entry: r });
      }
      if (req.method === 'POST' && sub === '/api/manual/undo') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const id = Number(b.id); if (!Number.isInteger(id)) return J({ error: 'bad id' }, 400);
        const r = await env.DB.prepare(`UPDATE manual_entries SET state='cancelled', done_at=? WHERE id=? AND state='pending' AND apply_after > ?`).bind(now(), id, now()).run();
        const cur = await env.DB.prepare(`SELECT ${MCOLS} FROM manual_entries WHERE id=?`).bind(id).first();
        if (!cur) return J({ error: 'unknown entry' }, 404);
        if (!r.meta.changes) return J({ error: 'too_late', state: cur.state, entry: cur }, 409);
        return J({ ok: true, entry: cur });
      }
      if (req.method === 'GET' && sub === '/api/shop') {
        const r = await env.DB.prepare('SELECT as_of, received, json FROM shop_feed WHERE id=1').first();
        let rows = []; try { rows = r ? JSON.parse(r.json) : []; } catch {}
        return J({ now: now(), as_of: r ? r.as_of : null, received: r ? r.received : null, rows });
      }
      if (req.method === 'GET' && sub === '/api/manual') {
        const lim = Math.min(50, Math.max(1, parseInt(u.searchParams.get('limit') || '30') || 30));
        const rs = await env.DB.prepare(`SELECT ${MCOLS} FROM manual_entries ORDER BY id DESC LIMIT ?`).bind(lim).all();
        return J({ now: now(), undo_s: MANUAL_UNDO_S, entries: rs.results });
      }
      return NF();
    }
    if (p === '/api/alert-switch' || p === '/api/alert-switch/ack') {
      const auth = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
      if (!auth || !env.SWITCH_HASH || !eq(await sha(auth), env.SWITCH_HASH)) return NF();
      if (req.method === 'GET' && p === '/api/alert-switch') { const s = await switchState(env); return J({ state: s.state, pressed_at: s.pressed_at, nonce: s.nonce }); }
      if (req.method === 'POST' && p === '/api/alert-switch/ack') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        const cur = (await switchState(env));
        if (!b || typeof b.nonce !== 'string') return J({ error: 'nonce required' }, 400);
        // Idempotent per nonce: the same ack again just rewrites the same row. An ack for a press that has since been superseded is accepted but not stored.
        if (b.nonce !== cur.nonce) return J({ ok: true, superseded: true, current_nonce: cur.nonce });
        const num = (v) => Number.isInteger(v) && v >= 0 && v < 100000 ? v : null;
        const ts = (v) => Number.isFinite(Number(v)) && Number(v) > 0 ? Math.floor(Number(v) > 1e12 ? Number(v) / 1000 : Number(v)) : now();
        const held = (Array.isArray(b.held) ? b.held : []).slice(0, 100).map(x => (x && typeof x === 'object') ? { id: String(x.id ?? '').slice(0, 20), reason: String(x.reason ?? '').slice(0, 120) } : { id: String(x).slice(0, 20), reason: '' });
        const ack = { nonce: b.nonce, state: b.state === 'on' || b.state === 'off' ? b.state : cur.state, applied: b.applied !== false, ignored: b.ignored ? String(b.ignored).slice(0, 20) : null,
          applied_at: ts(b.applied_at), received_at: now(), active: num(b.active), total: num(b.total), held,
          fails: (Array.isArray(b.fails) ? b.fails : []).slice(0, 100).map(x => typeof x === 'object' ? JSON.stringify(x).slice(0, 80) : String(x).slice(0, 80)) };
        if (!ack.ignored && ack.applied && (ack.active === null || ack.total === null)) return J({ error: 'active and total must be integers when applied' }, 400);
        await kvSet(env, 'ack', ack);
        return J({ ok: true });
      }
      return NF();
    }
    if (p.startsWith('/box/')) {
      const auth = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
      if (!auth || !eq(await sha(auth), env.BOX_HASH)) return NF();
      if (req.method === 'POST' && p === '/box/tabs-sync') {
        const t = await req.text(); if (t.length > 1500000) return J({ error: 'too large' }, 413);
        let bd; try { bd = JSON.parse(t); } catch { return J({ error: 'bad json' }, 400); }
        const saved = [];
        if (bd.ledger && Array.isArray(bd.ledger.rows)) { await kvSet(env, 'tab_ledger', { synced_at: now(), data: bd.ledger }); saved.push('ledger'); }
        if (bd.alerts && Array.isArray(bd.alerts.alerts)) { await kvSet(env, 'tab_alerts', { synced_at: now(), data: bd.alerts }); saved.push('alerts'); }
        return J({ ok: true, saved });
      }
      if (req.method === 'POST' && p === '/box/push') {
        const b = await req.json(); const rows = (b.hits || []).slice(0, 200); let added = 0;
        for (const h of rows) {
          // A push-ingested row for the same hit already exists: enrich it with the poller's authoritative fields instead of duplicating.
          const hk = await env.DB.prepare(`SELECT id FROM hits WHERE src='hook' AND name=? AND unit_price=? AND ABS(at-?)<=300 AND (channel IS ? OR channel IS NULL) LIMIT 1`).bind(h.name, h.unit_price, h.at, h.channel ?? null).first();
          if (hk) {
            const u = await env.DB.prepare(`UPDATE hits SET alert_id=COALESCE(?, alert_id), item_id=COALESCE(?, item_id), label=COALESCE(?, label), alert_label=COALESCE(?, alert_label), cap=COALESCE(?, cap), channel=COALESCE(?, channel), room=COALESCE(?, room), owner=COALESCE(?, owner), shop_price=COALESCE(?, shop_price), shop_qty=COALESCE(?, shop_qty), shop_listing_ids=COALESCE(?, shop_listing_ids), shop_scan_at=COALESCE(?, shop_scan_at), src='hook+poll' WHERE id=?`)
              .bind(h.alert_id ?? null, h.item_id ?? null, h.label ?? null, h.alert_label ?? null, h.cap ?? null, h.channel ?? null, h.room ?? null, h.owner ?? null, h.shop_price ?? null, h.shop_qty ?? null, h.listing_ids ?? null, h.scan_at ?? null, hk.id).run();
            added += 0; continue;
          }
          const r = await env.DB.prepare(`INSERT OR IGNORE INTO hits (id, at, alert_id, item_id, name, label, alert_label, cap, unit_price, channel, room, owner, status, fixture, created, shop_price, shop_qty, shop_listing_ids, shop_scan_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`).bind(h.id, h.at, h.alert_id, h.item_id, h.name, h.label ?? null, h.alert_label ?? null, h.cap ?? null, h.unit_price, h.channel, h.room, h.owner, h.status, h.fixture ? 1 : 0, now(),
              h.shop_price ?? null, h.shop_qty ?? null, h.listing_ids ?? null, h.scan_at ?? null).run();
          added += r.meta.changes;
          if (r.meta.changes && !h.fixture && (h.status || 'sent') === 'sent' && now() - h.at < 900) ctx.waitUntil(pushAll(env, { id: h.id, at: h.at, name: h.name, unit_price: h.unit_price, channel: h.channel, room: h.room, owner: h.owner, status: 'sent' }));
        }
        return J({ ok: true, added });
      }
      // Backfill the matched shop listing (exact shop price + units) onto hits already stored. Touches only shop_* columns.
      if (req.method === 'POST' && p === '/box/shop') {
        const b = await req.json(); const rows = (b.shops || []).slice(0, 200); let updated = 0;
        for (const h of rows) {
          const r = await env.DB.prepare(`UPDATE hits SET shop_price=COALESCE(?, shop_price), shop_qty=COALESCE(?, shop_qty), shop_listing_ids=COALESCE(?, shop_listing_ids), shop_scan_at=COALESCE(?, shop_scan_at) WHERE id=?`)
            .bind(h.shop_price ?? null, h.shop_qty ?? null, h.listing_ids ?? null, h.scan_at ?? null, String(h.id)).run();
          updated += r.meta.changes;
        }
        return J({ ok: true, updated });
      }
      if (req.method === 'GET' && p === '/box/taps') {
        const after = parseInt(u.searchParams.get('after') || '0') || 0;
        const rs = await env.DB.prepare(`SELECT t.id, t.hit_id, t.action, t.price, t.qty, t.ts, h.at, h.alert_id, h.item_id, h.name, h.label, h.cap, h.unit_price, h.channel, h.room, h.owner
          FROM taps t JOIN hits h ON h.id = t.hit_id WHERE t.id > ? ORDER BY t.id LIMIT 50`).bind(after).all();
        return J({ taps: rs.results });
      }
      if (req.method === 'POST' && p === '/box/result') {
        const b = await req.json();
        await env.DB.prepare('UPDATE taps SET result_ok=?, result_text=? WHERE id=?').bind(b.ok ? 1 : 0, String(b.text || '').slice(0, 400), b.tap_id).run();
        return J({ ok: true });
      }
      if (req.method === 'POST' && p === '/box/shop-feed') {
        const t = await req.text(); if (t.length > 400000) return J({ error: 'too large' }, 413);
        let b; try { b = JSON.parse(t); } catch { return J({ error: 'bad json' }, 400); }
        const c = shopFeedCheck(b); if (c.err) return J({ error: c.err }, 400);
        await env.DB.prepare('INSERT OR REPLACE INTO shop_feed (id, as_of, received, json) VALUES (1, ?, ?, ?)').bind(c.feed.as_of, now(), JSON.stringify(c.feed.rows)).run();
        return J({ ok: true, rows: c.feed.rows.length });
      }
      if (req.method === 'POST' && p === '/box/manual/claim') {
        let b = {}; try { b = await req.json(); } catch {}
        const lim = Math.min(20, Math.max(1, Number(b.limit) || 20)), t = now();
        // One statement = atomic: due pending entries, plus entries stuck in 'claimed' for over 5 min (bridge crash), move to claimed.
        const rs = await env.DB.prepare(`UPDATE manual_entries SET state='claimed', claimed_at=? WHERE id IN (SELECT id FROM manual_entries WHERE (state='pending' AND apply_after <= ?) OR (state='claimed' AND claimed_at < ?) ORDER BY id LIMIT ?) RETURNING ${MCOLS}`)
          .bind(t, t, t - 300, lim).all();
        return J({ entries: (rs.results || []).sort((a, c) => a.id - c.id) });
      }
      if (req.method === 'POST' && p === '/box/manual/result') {
        let b; try { b = await req.json(); } catch { return J({ error: 'bad json' }, 400); }
        if (!['written', 'rejected', 'failed'].includes(b.state)) return J({ error: 'bad state' }, 400);
        const r = await env.DB.prepare(`UPDATE manual_entries SET state=?, result_ok=?, result_text=?, done_at=? WHERE id=? AND state='claimed'`).bind(b.state, b.ok ? 1 : 0, String(b.text || '').slice(0, 400), now(), Number(b.id)).run();
        if (!r.meta.changes) return J({ error: 'not claimed' }, 409);
        return J({ ok: true });
      }
      if (req.method === 'POST' && p === '/box/purge-fixture') {
        await env.DB.prepare("DELETE FROM taps WHERE hit_id IN (SELECT id FROM hits WHERE fixture=1 OR name LIKE 'TEST%')").run();
        await env.DB.prepare("DELETE FROM hits WHERE fixture=1 OR name LIKE 'TEST%'").run();
        return J({ ok: true });
      }
    }
    return NF();
  }
}
