import json, time, sys
sys.path.insert(0,"/workspace/maple/flip-scout")
import research_rules as rr
sim = json.load(open("sim.json"))["alerts"]
dec = json.load(open("decide.json"))
from roster import full_roster as roster
ros = roster()
MID = time.mktime(time.strptime("2026-12-02 00:00", "%Y-%m-%d %H:%M"))


def run(dc, thr, t_lo=None, t_hi=None):
    open_until = 0; n = w = 0; net = net2 = 0
    for d in dc:
        if t_lo is not None and d["t"] < t_lo: continue
        if t_hi is not None and d["t"] >= t_hi: continue
        if d["ask2"] > thr or d["t"] < open_until:
            continue
        fill = min(thr, d["ask2"])
        if rr.store_net(d["target"]) - fill <= 0 or (d.get("spd") or 0) < 20:
            continue
        open_until = d["t"] + 2 * 86400
        n += 1; w += (d["net1"] - fill) > 0; net += d["net1"] - fill; net2 += d["net2"] - fill
    return dict(n=n, wins=w, net=int(net), net_k2=int(net2))


out = {}
for a in ros:
    dc = sim[str(a["id"])]["dec"]
    mb = dec[str(a["id"])]["mb"]
    cap0 = a["cap"] or 0
    cands = sorted(set([d["ask2"] for d in dc if d["ask2"] <= mb] + ([cap0] if cap0 and cap0 <= mb else [])))
    best = None
    for thr in cands:
        h1 = run(dc, thr, t_hi=MID); h2 = run(dc, thr, t_lo=MID); f = run(dc, thr)
        if f["n"] >= 3 and h1["net"] > 0 and h2["net"] > 0:
            if best is None or (f["net"], f["n"]) > (best["net"], best["n"]):
                best = dict(thr=thr, **f, h1=h1, h2=h2)
    at = run(dc, a["cap"]) if a["cap"] else dict(n=0,wins=0,net=0,net_k2=0)
    out[a["id"]] = dict(best=best, at_cap=at, mb=mb)
json.dump(out, open("choose.json", "w"))
for a in ros:
    o = out[a["id"]]; b = o["best"]; at = o["at_cap"]
    bs = f"| CHOSEN thr={b['thr']:,} n={b['n']} w={b['wins']} net={b['net']:+,} k2={b['net_k2']:+,} h1={b['h1']['net']:+,} h2={b['h2']['net']:+,}" if b else "| no robust threshold"
    print(("LIVE " if a["applied"] else "drop ") + a["applied_verdict"][:4], a["id"], a["group"][:4], a["name"][:30], "cap", a["cap"], "maxbuy", o["mb"],
          f"| at cap n={at['n']} {at['net']:+,}", bs)
