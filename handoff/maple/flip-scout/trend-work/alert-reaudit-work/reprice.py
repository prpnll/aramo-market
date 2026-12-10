import json
from roster import roster
import os
GATE = os.environ.get("GATE") == "1"
sim = json.load(open("sim.json"))["alerts"]
now = json.load(open("now.json"))["alerts"]
ros = roster()


def run(dec, thr):
    open_until = 0; n = w = 0; net = net2 = 0; marked = 0
    for d in dec:
        if d["ask2"] > thr or d["t"] < open_until:
            continue
        if GATE and d["net1"] - min(thr, d["ask2"]) <= 0:
            continue   # plan gate at decision time: sell target net of fee must beat the buy price
        if GATE and (d.get("spd") or 0) < 20:
            continue
        open_until = d["t"] + 2 * 86400
        fill = min(thr, d["ask2"])
        p = d["net1"] - fill
        n += 1; w += p > 0; net += p; net2 += d["net2"] - fill
        marked += d["how"] != "filled"
    return dict(n=n, wins=w, net=int(net), net_k2=int(net2), marked=marked)


def thresholds(a, s, r):
    xs = set(d["ask2"] for d in s["dec"])
    xs.add(a["cap"])
    for k in ("flip_max_buy_0", "dip_cap"):
        if r.get(k):
            xs.add(r[k])
    return sorted(xs)


out = {}
for a in ros:
    s = sim[str(a["id"])]; r = now[str(a["id"])]
    curve = []
    for thr in thresholds(a, s, r):
        e = run(s["dec"], thr)
        curve.append(dict(thr=thr, **e))
    out[a["id"]] = curve
json.dump(out, open("curve.json", "w"))
for a in ros:
    c = out[a["id"]]
    at = [x for x in c if x["thr"] == a["cap"]][0]
    ok = [x for x in c if x["n"] >= 1]
    best = max(ok, key=lambda x: (x["net"], x["n"])) if ok else None
    bs = f"| best thr={best['thr']:,} n={best['n']} {best['net']:+,} k2={best['net_k2']:+,} marked={best['marked']}" if best else "| none"
    print(("LIVE " if a["applied"] else "drop ") + a["applied_verdict"][:4], a["id"], a["name"][:30], "cap", a["cap"],
          f"at cap n={at['n']} {at['net']:+,}", bs)
