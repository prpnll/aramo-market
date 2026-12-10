"""Offline mock of api.mesos.watch for testing the collector (no real data)."""
import json, random, time, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
T0 = time.time(); BASE_SEQ = 4_600_000; DAILY = {"rem": 4900}
ITEMS = [(1082002, "Steel Fingerless Gloves"), (2040001, "Hat Accuracy Scroll"), (2070000, "Subi Throwing-Stars"), (4000000, "Blue Snail Shell")]
def seq_now(): return BASE_SEQ + int((time.time() - T0) * 20)
def listing(seq):
    r = random.Random(seq); iid, name = ITEMS[seq % len(ITEMS)]
    return {"seq": seq, "item_id": iid, "name": name, "shop_id": f"shop-{seq//7}", "channel": r.randint(1, 40), "room": r.randint(1, 20),
            "owner": f"S{seq%97}", "title": "t", "unit_price": 1000 + seq % 500, "price": 1000 + seq % 500, "per_bundle": 1, "bundles": 2,
            "stats": {"watk": 2, "slots": 5} if iid == 1082002 else None, "listed_at": int(T0) + (seq - BASE_SEQ)//20, "seen_at": int(time.time()), "x": 1, "y": 2, "area": [0, 0, 10, 10]}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, market=True):
        b = json.dumps(body).encode(); self.send_response(code); self.send_header("content-type", "application/json")
        self.send_header("x-ratelimit-limit", "60"); self.send_header("x-ratelimit-remaining", "50"); self.send_header("x-ratelimit-reset", "1")
        if market:
            DAILY["rem"] -= 1
            self.send_header("x-ratelimit-daily-limit", "5000"); self.send_header("x-ratelimit-daily-remaining", str(DAILY["rem"])); self.send_header("x-ratelimit-daily-reset", "3600")
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if not self.headers.get("Authorization", "").startswith("Bearer "): return self.send(401, {"error": "unauthorized"}, False)
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; p = u.path
        if p == "/v1/credits": return self.send(200, {"plan": "tycoon", "credits": 0}, False)
        if q.get("world") != "windia": return self.send(400, {"error": "bad_request", "message": "test expects world=windia"})
        if p == "/v1/listings":
            lim = min(150, int(q.get("limit", 50))); latest = seq_now(); since = int(q.get("since", 0))
            top = int(q["before"]) - 1 if "before" in q else latest
            seqs = [s for s in range(top, max(since, top - lim), -1)]
            nb = seqs[-1] if seqs and seqs[-1] > since + 1 and seqs[-1] > BASE_SEQ - 3000 else None
            return self.send(200, {"generated_at": int(time.time()), "complete": nb is None, "latest_seq": latest, "next_before": nb, "listings": [listing(s) for s in seqs], "world": "windia"})
        if p == "/v1/prices":
            ids = [int(x) for x in q["ids"].split(",")]
            return self.send(200, {"generated_at": int(time.time()) // 60 * 60, "days": int(q.get("days", 30)), "world": "windia",
                "items": [{"item_id": i, "name": dict(ITEMS).get(i), "typical": 2000, "sales": 10, "sales_30d": 30, "listings": 5, "stores": 4, "channels": 3,
                           "cheapest_unit": 1999, "cheapest_where": {"channel": 5, "room": 17, "owner": "X", "seen_at": int(time.time())}, "newest_seen_at": int(time.time())} for i in ids]})
        if p.startswith("/v1/items/") and p.endswith("/sales"):
            iid = int(p.split("/")[3]); before = int(q.get("before", int(time.time()))); days = int(q.get("days", 30))
            floor = int(time.time()) - days * 86400
            ts = [t for t in range(before - 1, before - 1 - 150 * 3600, -3600) if t > floor]
            nb = ts[-1] if ts and ts[-1] - 3600 > floor else None
            sales=[]
            for i,t in enumerate(ts):
                sales.append({"sold_at": t, "unit_price": 1500 + t % 300, "quantity": 0 if i % 3 == 0 else 1, "time_to_sell": None if i % 3 == 0 else 600,
                    "channel": 3, "room": 7, "shop_id": f"s{t%11}", "owner": "o", "title": "x", "stats": None})
            return self.send(200, {"world": "windia", "next_before": nb, "truncated": nb is not None, "sales": sales})
        if p.startswith("/v1/items/") and p.endswith("/listings"):
            iid = int(p.split("/")[3]); return self.send(200, {"world": "windia", "next_after": None, "truncated": False, "listings": [dict(listing(BASE_SEQ + k), item_id=iid) for k in range(5)]})
        if p == "/v1/smegas":
            return self.send(200, {"world": "windia", "window": 604800, "next": None, "smegas": [{"id": 1, "at": int(time.time()), "ch": 3, "kind": "smega", "sender": "a", "text": "wts gloves 2m", "item_id": None, "item_name": None, "item": None, "intent": "sell", "price": 2000000}]})
        if p.startswith("/v1/alerts"): return self.send(500, {"error": "collector must never call alerts"})
        self.send(404, {"error": "not_found"})
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
