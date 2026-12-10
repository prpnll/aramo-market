import json, time
sim = json.load(open("sim.json"))["alerts"]
now = json.load(open("now.json"))["alerts"]
from roster import roster
ros = roster()
LST0 = json.load(open("sim.json"))["lst0"]
END = json.load(open("sim.json"))["end"]
MID = time.mktime(time.strptime("2026-12-02 00:00", "%Y-%m-%d %H:%M"))


def run(dec, thr, gated=True, t_lo=None, t_hi=None):
    open_until = 0; n = w = 0; net = net2 = 0
    for d in dec:
        if t_lo is not None and d["t"] < t_lo: continue
        if t_hi is not None and d["t"] >= t_hi: continue
        if d["ask2"] > thr or d["t"] < open_until:
            continue
        fill = min(thr, d["ask2"])
        if gated and (d["net1"] - fill <= 0 or (d.get("spd") or 0) < 20):
            continue
        open_until = d["t"] + 2 * 86400
        n += 1; w += (d["net1"] - fill) > 0; net += d["net1"] - fill; net2 += d["net2"] - fill
    return dict(n=n, wins=w, net=int(net), net_k2=int(net2))


res = {}
for a in ros:
    s = sim[str(a["id"])]; r = now[str(a["id"])]
    dec = s["dec"]
    cands = sorted(set([a["cap"]] + [d["ask2"] for d in dec]))
    mb = (r.get("list_net") or 0) - 1
    curve = []
    for thr in cands:
        full = run(dec, thr)
        h1 = run(dec, thr, t_hi=MID); h2 = run(dec, thr, t_lo=MID)
        curve.append(dict(thr=thr, **full, h1=h1, h2=h2))
    res[a["id"]] = dict(mb=mb, curve=curve)
json.dump(res, open("decide.json", "w"))
for a in ros:
    R = res[a["id"]]; c = R["curve"]
    at = [x for x in c if x["thr"] == a["cap"]][0]
    # best by min(h1,h2) positive then total
    ok = [x for x in c if x["n"] >= 1]
    rob = [x for x in ok if x["h1"]["net"] > 0 and x["h2"]["net"] > 0]
    best = max(rob, key=lambda x: (x["net"], x["n"])) if rob else (max(ok, key=lambda x: (x["net"], x["n"])) if ok else None)
    bs = (f"| robust-best thr={best['thr']:,} n={best['n']} {best['net']:+,} h1={best['h1']['net']:+,} h2={best['h2']['net']:+,} (robust={best in rob})") if best else "| none"
    print(("LIVE " if a["applied"] else "drop ") + a["applied_verdict"][:4], a["id"], a["group"][:4], a["name"][:28], "cap", a["cap"], "maxbuy", R["mb"],
          f"| at cap n={at['n']} {at['net']:+,} h1={at['h1']['net']:+,} h2={at['h2']['net']:+,}", bs)
