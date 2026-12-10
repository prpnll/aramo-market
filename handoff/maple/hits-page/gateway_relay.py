#!/usr/bin/env python3
"""Discord Gateway -> alert page relay (read-only listener).

Connects to the Discord Gateway as Ryan's own bot ("Aramo Alerts Relay"), listens for MESSAGE_CREATE in ONE channel
(#alerts, where mesos.watch's webhook posts each hit) and forwards content+embeds in Discord-webhook JSON to the Worker's
ingest route (/hook/<ingest secret>). The Worker dedupes against the poller (name+price+channel within 120/300 s) and pushes once.
Never sends anything to Discord (no posting, reactions, presence). REST use is limited to one read-only GET (startup self-check).
Logs ids and timings only: never the bot token, ingest secret or URL.

  gateway_relay.py            run forever (reconnect/resume with backoff; waits if the bot is not yet in the guild)
  gateway_relay.py --dry      connect and log, but do not POST to the ingest route
"""
from __future__ import annotations
import asyncio, base64, json, random, re, sys, time, urllib.request, urllib.error
from pathlib import Path
import websockets

HERE = Path(__file__).resolve().parent
GUILD_ID, CHANNEL_ID = "1575560710497239082", "1575560773059612844"
GW = "wss://gateway.discord.gg/?v=10&encoding=json"
INTENTS = (1 << 0) | (1 << 9) | (1 << 15)      # GUILDS + GUILD_MESSAGES + MESSAGE_CONTENT
EPOCH = 1420070400000
DRY = "--dry" in sys.argv
TOKEN = (HERE / "secrets/discord-bot.token").read_text().strip()
INGEST = json.loads((HERE / "config.json").read_text())["relay_base"].rstrip("/") + "/hook/" + (HERE / "secrets/ingest.secret").read_text().strip()


def log(*a):
    print(time.strftime("%F %T"), *a, flush=True)


def snow_ms(sid: str) -> int:
    return (int(sid) >> 22) + EPOCH


def walk(comps, texts, urls):
    for c in comps or []:
        if not isinstance(c, dict):
            continue
        if c.get("type") == 10 and c.get("content"):
            texts.append(c["content"])
        for it in c.get("items") or []:
            m = (it or {}).get("media") or {}
            if m.get("url"):
                urls.append(m["url"])
            if it.get("description"):
                texts.append(it["description"])
        if (c.get("media") or {}).get("url"):
            urls.append(c["media"]["url"])
        walk(c.get("components"), texts, urls)
        if c.get("accessory"):
            walk([c["accessory"]], texts, urls)


def card_of(urls):
    """mesos.watch's Components-V2 alert cards carry the exact hit as base64 JSON in the card image URL
    (p = exact price, n = name, c/r = channel/room, o = owner, i = item id, q = qty). Returns {} if absent."""
    for u in urls:
        m = re.search(r"/alert/card/([A-Za-z0-9_-]+)", u)
        if m:
            try:
                b = m.group(1)
                d = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)))
                if isinstance(d, dict) and d.get("n") and isinstance(d.get("p"), int):
                    return d
            except Exception:
                pass
    return {}


def to_webhook_body(d: dict) -> dict:
    """Discord message -> Discord-webhook JSON the Worker's parser reads. mesos.watch posts Components V2 (content/embeds empty),
    so flatten the text displays; when the card has exact data, add it as embed fields so the price is exact (the text only says '120k',
    the poller's exact 119999 is what the page dedupes on)."""
    texts, urls = [], []
    walk(d.get("components"), texts, urls)
    text = "\n".join(t for t in [d.get("content") or ""] + texts if t)
    embeds = list(d.get("embeds") or [])
    c = card_of(urls)
    if c:
        desc = f"Ch {c.get('c')} · Room {c.get('r')}" + (f" · Item ID #{c['i']}" if c.get("i") else "") + (f" · qty {c['q']}" if c.get("q") else "")
        fields = [{"name": "Item", "value": c["n"]}, {"name": "Price", "value": f"{c['p']:,} mesos"}]
        if c.get("o"):
            fields.append({"name": "Seller", "value": str(c["o"])})
        emb = {"title": c["n"], "description": desc, "fields": fields}
        img = next((u for u in urls if "/alert/card/" in u), None)
        if img:
            emb["image"] = {"url": img}  # mesos.watch map card (seller position); stored in hits.raw for the site's hit cards
        embeds = [emb] + embeds
    return {"content": text[:1900], "embeds": embeds}


def post_ingest(body: dict) -> tuple[int, float]:
    data = json.dumps(to_webhook_body(body)).encode()
    last = 0
    for attempt in range(3):
        t = time.time()
        req = urllib.request.Request(INGEST, data=data, method="POST", headers={"Content-Type": "application/json", "User-Agent": "aramo-gateway-relay/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                return r.status, time.time() - t
        except urllib.error.HTTPError as e:
            last = e.code
            if 400 <= e.code < 500 and e.code != 429:
                return e.code, time.time() - t
        except Exception as e:
            last = -1
            log("ingest error", type(e).__name__)
        time.sleep(0.4 * (attempt + 1))
    return last, 0.0


def rest_get(path: str):
    req = urllib.request.Request("https://discord.com/api/v10" + path, headers={"Authorization": "Bot " + TOKEN, "User-Agent": "DiscordBot (aramo-gateway-relay, 1.0)"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def selfcheck():
    try:
        m = rest_get(f"/channels/{CHANNEL_ID}/messages?limit=1")
        log(f"selfcheck: channel {CHANNEL_ID} readable, {len(m)} msg(s), latest id {m[0]['id'] if m else None}")
    except urllib.error.HTTPError as e:
        log(f"selfcheck: channel read HTTP {e.code}")
    except Exception as e:
        log("selfcheck error", type(e).__name__)


class Session:
    sid = None
    seq = None
    resume_url = None


S = Session()
seen_ids: set[str] = set()


async def handle_message(d: dict):
    t_gw = time.time()
    mid = d["id"]
    if d.get("channel_id") != CHANNEL_ID or mid in seen_ids:
        return
    seen_ids.add(mid)
    if len(seen_ids) > 500:
        seen_ids.clear()
    if not d.get("webhook_id"):
        log(f"skip msg {mid}: not a webhook post (author bot={bool(d.get('author', {}).get('bot'))})")
        return
    ms = snow_ms(mid)
    if DRY:
        log(f"DRY msg {mid} embeds={len(d.get('embeds') or [])} content_len={len(d.get('content') or '')} discord->gateway {t_gw*1000-ms:.0f}ms")
        return
    code, dt = await asyncio.get_running_loop().run_in_executor(None, post_ingest, d)
    log(f"msg {mid} discord->gateway {t_gw*1000-ms:.0f}ms; ingest {code} in {dt*1000:.0f}ms; total discord->accepted {time.time()*1000-ms:.0f}ms")


async def run_once():
    url = (S.resume_url + "/?v=10&encoding=json") if (S.sid and S.resume_url) else GW
    async with websockets.connect(url, max_size=8_000_000, ping_interval=None) as ws:
        hello = json.loads(await ws.recv())
        interval = hello["d"]["heartbeat_interval"] / 1000
        acked = True

        async def beat():
            nonlocal acked
            await asyncio.sleep(interval * random.random())
            while True:
                if not acked:
                    log("heartbeat not acked; reconnecting")
                    await ws.close(code=4000)
                    return
                acked = False
                await ws.send(json.dumps({"op": 1, "d": S.seq}))
                await asyncio.sleep(interval)

        hb = asyncio.create_task(beat())
        if S.sid:
            await ws.send(json.dumps({"op": 6, "d": {"token": TOKEN, "session_id": S.sid, "seq": S.seq}}))
        else:
            await ws.send(json.dumps({"op": 2, "d": {"token": TOKEN, "intents": INTENTS,
                "properties": {"os": "linux", "browser": "aramo-relay", "device": "aramo-relay"}}}))
        try:
            async for raw in ws:
                m = json.loads(raw)
                op = m["op"]
                if m.get("s") is not None:
                    S.seq = m["s"]
                if op == 11:
                    acked = True
                elif op == 1:
                    await ws.send(json.dumps({"op": 1, "d": S.seq}))
                elif op == 7:
                    log("server asked to reconnect"); return
                elif op == 9:
                    log("invalid session, resumable =", m["d"])
                    if not m["d"]:
                        S.sid = S.seq = None
                    await asyncio.sleep(1 + random.random() * 4); return
                elif op == 0:
                    t, d = m["t"], m["d"]
                    if t == "READY":
                        S.sid, S.resume_url = d["session_id"], d["resume_gateway_url"]
                        log(f"READY user_id={d['user']['id']} guilds={[g['id'] for g in d['guilds']]}")
                    elif t == "RESUMED":
                        log("RESUMED")
                    elif t == "GUILD_CREATE":
                        chans = {c["id"]: c for c in d.get("channels", [])}
                        log(f"GUILD_CREATE guild={d['id']} expected={d['id'] == GUILD_ID} channels={len(chans)} alerts_channel_visible={CHANNEL_ID in chans}")
                        if d["id"] == GUILD_ID:
                            asyncio.get_running_loop().run_in_executor(None, selfcheck)
                    elif t == "GUILD_DELETE":
                        log("GUILD_DELETE guild=", d.get("id"), "unavailable=", d.get("unavailable"))
                    elif t == "MESSAGE_CREATE":
                        asyncio.create_task(handle_message(d))
        finally:
            hb.cancel()


async def main():
    backoff = 1
    while True:
        t0 = time.time()
        try:
            await run_once()
        except websockets.ConnectionClosed as e:
            code = e.rcvd.code if e.rcvd else None
            log("gateway closed code", code)
            if code in (4004, 4010, 4011, 4012, 4013, 4014):
                log("fatal gateway close code; waiting 5 min before retry (token/intents problem)")
                await asyncio.sleep(300)
            if code in (4007, 4009):
                S.sid = S.seq = None
        except Exception as e:
            log("gateway error", type(e).__name__, str(e)[:100])
        backoff = 1 if time.time() - t0 > 60 else min(backoff * 2, 30)
        await asyncio.sleep(backoff)


if __name__ == "__main__":
    log("gateway relay starting", "(DRY)" if DRY else "")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
