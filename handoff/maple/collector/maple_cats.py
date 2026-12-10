"""Item categories for the WINDIA collector.

Primary rules follow mesos.watch's public category tree (v3/categories.js,
captured in /workspace/maple/v3_categories.js): type/prefix cuts for scrolls,
equips, weapons, ammo, use, etc, setup, cash, and fashion-crate contents.

NX equips on the site use a JOBS table (`d()` / JOBS_OK) that is not published
as a standalone API or JSON. We therefore classify NX with:
  - official prefixes: 170xxxx (NX weapons), 180/181xxxx (pet equips)
  - official fashion-crate ID lists from that same file
  - the GMS cash-id pattern 1xx7xxx for armor/accessories (100–110)
  - name-tag / label / bubble rings (typically 1112xxx cosmetics)
This is an ID-range + official crate-list heuristic, not the site's exact JOBS test.
There is no /v1/items search endpoint; npc_prices.json has sell prices only.
"""
from math import log

# Fashion crate contents from mesos.watch v3/categories.js (Nov 2026)
CRATE_NX = {
    # 5222000 Mystery Fashion Crate
    1007196, 1007207, 1007219, 1007304, 1007341, 1007366, 1007376, 1007522,
    1017019, 1027016, 1027025, 1037007, 1047104, 1047107, 1047108, 1047122,
    1047148, 1047164, 1047218, 1047221, 1047244, 1057168, 1057182, 1057203,
    1057298, 1057317, 1057400, 1057437, 1067029, 1067044, 1067083, 1067085,
    1067096, 1067101, 1067142, 1067146, 1077084, 1077120, 1077124, 1077125,
    1077139, 1077179, 1087040, 1087045, 1107026, 1107038, 1107041, 1107063,
    1702146, 1702239,
    # 5222001 Founder's Mystery Fashion Crate
    1007003, 1007046, 1007061, 1007077, 1007091, 1007096, 1007116, 1007134,
    1007136, 1007139, 1007142, 1017022, 1027004, 1037003, 1047025, 1047027,
    1047035, 1047037, 1047043, 1047072, 1047076, 1047082, 1047090, 1047093,
    1057020, 1057022, 1057049, 1057091, 1057093, 1057097, 1067001, 1067009,
    1067015, 1067027, 1067056, 1067060, 1067076, 1077017, 1077029, 1077056,
    1077057, 1087020, 1107011, 1107015, 1112215, 1112222, 1702004, 1702010,
    1702012, 1702022,
    # 5222002 Halloween Mystery Fashion Crate
    1007013, 1007033, 1007102, 1007104, 1007115, 1007135, 1007287, 1007362,
    1007367, 1007368, 1007374, 1007465, 1007489, 1007525, 1007706, 1017000,
    1017021, 1017074, 1027019, 1047023, 1047058, 1057003, 1057024, 1057025,
    1057036, 1057037, 1057040, 1057052, 1057053, 1057058, 1057100, 1057346,
    1057354, 1067020, 1067166, 1077014, 1077034, 1077099, 1087005, 1087006,
    1087018, 1087036, 1107006, 1107012, 1107052, 1107065, 1702036, 1702096,
    1702325, 1702326,
    # 5222100 Aurora Mystery Fashion Crate
    1007143, 1007144, 1007145, 1007146, 1007147, 1017023, 1017024, 1027037,
    1047098, 1047099, 1047100, 1057092, 1057098, 1067080, 1067081, 1067082,
    1077059, 1077060, 1087021, 1112113, 1112223, 1112227, 1112231, 1702046,
    1702047, 1702048,
}

SCROLL_SUB = {
    100: "hats", 103: "earrings", 104: "tops", 105: "overalls", 106: "bottoms",
    107: "shoes", 108: "gloves", 109: "shields", 110: "capes", 130: "1h_swords",
    131: "1h_axes", 132: "1h_maces", 133: "daggers", 137: "wands", 138: "staves",
    140: "2h_swords", 141: "2h_axes", 142: "2h_maces", 143: "spears",
    144: "polearms", 145: "bows", 146: "crossbows", 147: "claws", 180: "pet",
}
EQUIP_SUB = {
    100: "hats", 101: "face", 102: "eye", 103: "earrings", 104: "tops",
    105: "overalls", 106: "bottoms", 107: "shoes", 108: "gloves", 109: "shields",
    110: "capes", 111: "rings", 112: "pendants", 113: "belts", 114: "medals",
    180: "pet_equips", 181: "pet_equips",
}
WEAPON_SUB = {
    130: "1h_swords", 131: "1h_axes", 132: "1h_maces", 133: "daggers",
    137: "wands", 138: "staves", 140: "2h_swords", 141: "2h_axes", 142: "2h_maces",
    143: "spears", 144: "polearms", 145: "bows", 146: "crossbows", 147: "claws",
    148: "knuckles", 149: "guns", 170: "nx_weapons",
}
# troll / typo prices on the FM are common (11e9, 99e9, ...); ignore above this.
# Tighter than collector/mwlib.MAX_SANE_PRICE (2_147_483_647); unit_price<=PRICE_CLIP
# already excludes overflow rows from the listing median (AM-31).
PRICE_CLIP = 50_000_000

# bucket caps for the profit watchlist (max profit fast; gameplay back-burnered)
BUCKET_CAPS = {"scrolls": 32, "nx": 36, "equipment": 24, "stars": 8, "other": 14}
MIN_MEDIAN = {"scrolls": 20_000, "nx": 30_000, "equipment": 50_000, "stars": 10_000, "other": 80_000}


# Items Ryan ordered off the watchlist for good; the profit retune must never re-add them.
EXCLUDED_ITEMS = {1472018: "Steel Slain - Ryan 2026-12-05 17:45: 'Take the steel slain off completely'"}

def is_nx_equip(item_id, name=""):
    h = item_id // 10_000
    if h == 170 or h in (180, 181) or item_id in CRATE_NX:
        return True
    if 100 <= h <= 119 and (item_id // 1000) % 10 == 7:
        return True
    n = (name or "").lower()
    if h == 111 and any(k in n for k in ("label", "name tag", "word bubble", "thought bubble", "chat ring")):
        return True
    return False


def classify(item_id, name=""):
    """Return dict: top, sub, bucket, is_nx. bucket is the profit-watch grouping."""
    l, h, r = item_id // 1_000_000, item_id // 10_000, item_id // 1_000
    name = name or ""
    nx = is_nx_equip(item_id, name)
    if 2_040_000 <= item_id <= 2_049_999:
        top = "scrolls"
        sub = "special" if item_id >= 2_049_000 else SCROLL_SUB.get(100 + (item_id // 100) % 100, "scrolls")
    elif l == 1 and (130 <= h <= 149 or h == 170):
        top, sub = "weapons", WEAPON_SUB.get(h, "weapons")
    elif l == 1:
        top = "equips"
        if h in (180, 181):
            sub = "pet_equips"
        elif nx:
            sub = "nx_equips"
        else:
            sub = EQUIP_SUB.get(h, "other_equips")
    elif r in (2060, 2061, 2070, 2330):
        top, sub = "ammo", {2060: "arrows_bow", 2061: "arrows_xbow", 2070: "stars", 2330: "bullets"}[r]
    elif l == 2:
        top = "use"
        if 2000 <= r <= 2009:
            sub = "potions"
        elif 2010 <= r <= 2029:
            sub = "food"
        elif 2030 <= r <= 2039:
            sub = "return"
        else:
            sub = "other_use"
    elif l == 4:
        top = "etc"
        if r == 4000:
            sub = "drops"
        elif 4004 <= r <= 4029 and r != 4006:
            sub = "ores"
        elif r == 4003 or 4130 <= r <= 4139:
            sub = "materials"
        else:
            sub = "other_etc"
    elif l == 3:
        top = "setup"
        if r == 3000:
            sub = "furniture"
        elif 3010 <= r <= 3019:
            sub = "chairs"
        elif 3020 <= r <= 3029:
            sub = "storage"
        elif 3030 <= r <= 3039:
            sub = "stations"
        else:
            sub = "other_setup"
    elif r == 5222:
        top, sub = "boxes", "fashion_crate"
    elif l == 5:
        top = "cash"
        if 5000 <= r <= 5009:
            sub = "pets"
        elif 5170 <= r <= 5199:
            sub = "pet_items"
        elif 5150 <= r <= 5159 or 5550 <= r <= 5559:
            sub = "beauty"
        elif 5070 <= r <= 5079:
            sub = "megaphones"
        elif 5120 <= r <= 5129:
            sub = "effects"
        else:
            sub = "other_cash"
    else:
        top, sub = "other", "unknown"

    if top == "scrolls":
        bucket = "scrolls"
    elif nx or top == "boxes" or sub in ("nx_equips", "nx_weapons", "pet_equips"):
        bucket = "nx"
    elif top in ("equips", "weapons"):
        bucket = "equipment"
    elif sub == "stars":
        bucket = "stars"
    elif top in ("cash", "boxes") or (top in ("etc", "use", "setup") and sub not in
                                      ("ores", "potions", "food", "return", "arrows_bow", "arrows_xbow", "bullets")):
        bucket = "other"
    else:
        bucket = "gameplay"  # potions, arrows, ores, return, food, low setup, etc.
    if sub == "ores" or top in ("use",) and sub in ("potions", "food", "return"):
        bucket = "gameplay"
    if top == "ammo" and sub != "stars":
        bucket = "gameplay"
    return {"top": top, "sub": sub, "bucket": bucket, "is_nx": int(nx)}


def _median(xs):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[len(xs) // 2]


def item_stats(con, item_id):
    prices = [r[0] for r in con.execute(
        "SELECT unit_price FROM listings WHERE item_id=? AND unit_price>0 AND unit_price<=?",
        (item_id, PRICE_CLIP))]
    row = con.execute("SELECT name, COALESCE(feed_listing_count,0) FROM items WHERE item_id=?", (item_id,)).fetchone()
    name, feed = (row if row else (None, 0))
    nlist = con.execute("SELECT COUNT(*) FROM listings WHERE item_id=?", (item_id,)).fetchone()[0]
    typ = con.execute("SELECT typical, sales, sales_30d FROM latest_prices WHERE item_id=? AND days=30",
                      (item_id,)).fetchone()
    typical = typ[0] if typ else None
    sales_30d = typ[2] if typ else None
    return {"name": name, "feed": feed or 0, "listings": nlist, "median": _median(prices),
            "typical": typical, "sales_30d": sales_30d}


def score(st, bucket, name=""):
    """Higher = more worth watching for fast profit (activity x value)."""
    med = st["median"] or st["typical"] or 0
    act = max(st["feed"], st["listings"], (st["sales_30d"] or 0) / 10, 1)
    s = log(1 + act) * log(1 + med)
    n = (name or st.get("name") or "").lower()
    if bucket == "scrolls" and any(k in n for k in ("greater", "intermediate", "chaos", "dark scroll", "white scroll")):
        s *= 1.25
    if bucket == "stars":
        s *= 1.1
    if st["sales_30d"]:
        s *= 1 + min(log(1 + st["sales_30d"]) / 10, 0.4)
    return s


def eligible(st, bucket, name=""):
    if bucket == "gameplay":
        return False
    med = st["median"] or st["typical"] or 0
    floor = MIN_MEDIAN.get(bucket, 80_000)
    n = (name or st.get("name") or "").lower()
    # keep well-known high-tier names even if the listing median is messy
    if bucket == "scrolls" and any(k in n for k in ("greater", "intermediate", "chaos", "white scroll", "dark scroll")):
        return med >= 10_000 or (st["feed"] + st["listings"]) >= 8
    if bucket == "nx" and (st["feed"] + st["listings"]) >= 15 and med >= 20_000:
        return True
    return med >= floor and (st["feed"] + st["listings"]) >= 2


def seed_profit_watchlist(con, now_fn=None):
    """(Re)seed the active watchlist for max-profit items. Does not delete rows or sales.

    Deactivates ores / low-value ETC / potions and other gameplay auto-picks.
    Keeps or adds top-traded scrolls, NX, equipment, stars, and high-value other.
    Returns a summary dict.
    """
    import json, time
    now = (now_fn or (lambda: int(time.time())))()
    # annotate every known item
    items = list(con.execute("SELECT item_id, name FROM items"))
    stats = {}
    for item_id, name in items:
        c = classify(item_id, name)
        st = item_stats(con, item_id)
        st.update(c)
        st["score"] = score(st, c["bucket"], name)
        stats[item_id] = st
        con.execute("UPDATE items SET category=?, subcategory=?, bucket=?, is_nx=?, median_unit=? WHERE item_id=?",
                    (c["top"], c["sub"], c["bucket"], c["is_nx"], st["median"], item_id))

    # pick per bucket
    chosen = {}
    for bucket, cap in BUCKET_CAPS.items():
        cands = [iid for iid, st in stats.items() if st["bucket"] == bucket and eligible(st, bucket, st["name"])]
        cands.sort(key=lambda iid: -stats[iid]["score"])
        for iid in cands[:cap]:
            chosen[iid] = bucket

    # also keep already-active high-value items that missed a cap but are eligible
    for r in con.execute("SELECT item_id FROM watchlist WHERE active=1"):
        iid = r[0]
        st = stats.get(iid) or {**classify(iid, ""), **item_stats(con, iid)}
        if iid not in chosen and st.get("bucket") != "gameplay" and eligible(st, st.get("bucket") or "other", st.get("name")):
            chosen[iid] = st.get("bucket") or "other"

    # Ryan 2026-12-05 17:45 (via Lead/Chief): "Take the steel slain off completely". Never re-seed these.
    for iid in EXCLUDED_ITEMS:
        chosen.pop(iid, None)

    # deactivate gameplay / low-value current picks; do not delete history
    deactivated, kept, added = [], [], []
    for r in con.execute("SELECT item_id, name, source, active FROM watchlist"):
        iid, name, source, active = r
        st = stats.get(iid) or classify(iid, name)
        if iid not in chosen:
            if active:
                reason = f"retune: bucket={st.get('bucket')} median={st.get('median')} (ores/gameplay/low-value skipped)"
                con.execute("UPDATE watchlist SET active=0, notes=? WHERE item_id=?", (reason, iid))
                con.execute("UPDATE backfill_progress SET status='paused', error='watchlist deactivated in profit retune', updated_at=? "
                            "WHERE item_id=? AND status IN ('pending','running')", (now, iid))
                deactivated.append((iid, name, st.get("bucket"), st.get("median")))
        else:
            pri = 50 + min(40, int(stats[iid]["score"] * 3))
            note = (f"profit retune; bucket={chosen[iid]} {st.get('top')}/{st.get('sub')}; "
                    f"median={st.get('median')} feed={st.get('feed')} typ={st.get('typical')}")
            con.execute("UPDATE watchlist SET active=1, category=?, source=CASE WHEN source='auto_feed_top' THEN 'profit_seed' ELSE source END, "
                        "priority=MAX(priority, ?), notes=? WHERE item_id=?",
                        (chosen[iid], pri, note, iid))
            kept.append(iid)

    for iid, bucket in chosen.items():
        if iid in kept:
            continue
        st = stats[iid]
        pri = 50 + min(40, int(st["score"] * 3))
        note = (f"profit retune; bucket={bucket} {st['top']}/{st['sub']}; "
                f"median={st['median']} feed={st['feed']} typ={st['typical']}")
        con.execute("""INSERT INTO watchlist(item_id,name,source,priority,active,added_at,added_by,notes,category)
            VALUES(?,?,?,?,1,?,?,?,?)
            ON CONFLICT(item_id) DO UPDATE SET active=1, source='profit_seed', priority=excluded.priority,
              notes=excluded.notes, category=excluded.category, name=COALESCE(excluded.name, watchlist.name)""",
                    (iid, st["name"], "profit_seed", pri, now, "collector", note, bucket))
        added.append(iid)
        kept.append(iid)  # now active

    # enqueue backfill jobs for active watch items (sales 90d + current listings)
    for iid in chosen:
        con.execute("""INSERT OR IGNORE INTO backfill_progress(job,item_id,days,status,started_at,updated_at)
            VALUES('sales',?,90,'pending',?,?)""", (iid, now, now))
        con.execute("""INSERT OR IGNORE INTO backfill_progress(job,item_id,days,status,started_at,updated_at)
            VALUES('item_listings',?,1,'pending',?,?)""", (iid, now, now))
        # if previously paused because we deactivated, and now chosen, resume
        con.execute("""UPDATE backfill_progress SET status='pending', error=NULL, updated_at=?
            WHERE item_id=? AND job IN ('sales','item_listings') AND status='paused'""", (now, iid))

    # pause feed-history backfill so leftover budget goes to sales + current listings
    con.execute("""UPDATE backfill_progress SET status='paused', error='paused in favor of sales+item_listings backfill', updated_at=?
        WHERE job='feed_history' AND status IN ('pending','running')""", (now,))

    summary = {
        "at": now, "method": "mesos.watch category tree + NX ID heuristic + listing median/activity",
        "active": len(chosen), "added": len(added), "kept": len(set(kept)),
        "deactivated": len(deactivated),
        "by_bucket": {b: sum(1 for v in chosen.values() if v == b) for b in BUCKET_CAPS},
        "deactivated_ids": [{"item_id": i, "name": n, "bucket": b, "median": m} for i, n, b, m in deactivated],
    }
    con.execute("INSERT INTO meta VALUES('watchlist_profit_seed', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (json.dumps(summary, default=str),))
    return summary
