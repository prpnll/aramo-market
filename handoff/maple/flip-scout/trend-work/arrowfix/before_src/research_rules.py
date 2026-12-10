#!/usr/bin/env python3
"""Research-Page rules for Flip Scout (Ryan approved 2026-12-06 11:40 CET via Lead/CoS).

Page: https://cursor.com/canvas/store-e90c08a8-07e9-4c8a-abb8-ecf4d0a437d2/575fb8a3-ac87-4c53-b1f1-234b928207bf
section "Change in Ryan's setup", changes 2-8 and 10. One shared module so scan.py,
scroll_gamble.py, relist_sheet.py and plan_build.py all apply the same numbers.

Read-only helpers: nothing here writes market.db, alerts, the ledger, or messages anyone.
Parameters marked [PAGE] come from the Page; [DEFAULT] are Flip Scout's own picks.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import switches as SW

BERLIN = ZoneInfo("Europe/Berlin")
HERE = Path(__file__).resolve().parent
PATCH_FILE = HERE / "patch_dates.json"
DAY = 86400

# ---------------------------------------------------------------- parameters
# Change 2: scrolled gear priced from same-roll sales; math only -> clear discount; n=0 -> tight risk cap
TYPICAL_MIN_N = 3            # [PAGE #1] a typical price needs >=3 sales of that exact copy
THEORY_DISCOUNT = 0.60       # [PAGE #2 examples] Jonn: 400k theory -> ask 200-250k (50-62%); Hikouki 25.44M math -> 16M fair (63%). We list math-only states at 60% of theory.
THIN_SAMEROLL_FACTOR = 0.85  # [DEFAULT] 1-2 same-roll sales (below the n>=3 typical bar): 85% of their median, never above 60% theory if theory is lower
N0_RISK_CAP = 250_000        # [PAGE #2] Hikouki: would not risk more than 200-300k with no sale data -> 250k max spend on a play that leans on n=0 states
MODEL_MASS_LIMIT = 0.25      # [DEFAULT] a play "leans on" states without a typical (n<3: same-roll thin or math only) when >=25% of its outcome probability sits on them

# Change 3: buy under typical, sell at typical / sale median
BUY_FRAC = None              # retired 2026-12-06 (one rule): max buy = store_net(resale) - 1, see max_buy()
THIN_N = 5                   # [PAGE #3 / mesos.watch] "cautious: few sales" -> THIN when the price window has n<5
ASK_MAX_AGE_MIN = 30          # [PAGE #9] listings are perishable (gone in ~20 min); only asks seen in the last 30 min count
CONFIRM_LINE = "Confirm it's still live in game at this price before you buy (cheap asks vanish in ~20-30 min)."

# Change 4: relist rhythm
RELIST_TIMES_BERLIN = ("09:00", "15:00", "21:00")   # [PAGE #4] 2-3 close-and-relists a day; [DEFAULT] the times. 09:00 + 21:00 are the minimum pair.
SCANNER_VISIT_MIN = 10       # [PAGE #4] a scanner visit takes ~10 min after reopening

# Change 5: dirty asks
BAIT_RATIO = 8               # [PAGE #5] "bait row next to an identical 10x row"; 8x leaves room for rounding (99,999 vs 799,999)
RESCAN_LOOKBACK_H = 48       # [DEFAULT]
RESCAN_MAX_LIFE_MIN = 40     # [DEFAULT] the low row was only up briefly (one or two scans)
RESCAN_RELIST_H = 6          # [DEFAULT] then the same seller listed the same copy higher within 6h
RESCAN_UP_RATIO = 1.5        # [DEFAULT] "listed higher" = at least 1.5x the low price
STACK_ABS_TOL = 2            # [DEFAULT] price must equal unit_price x per_bundle (+-2 mesos rounding)
STACK_SINGLE_X = 50          # [DEFAULT] a single unit priced >=50x the sold median looks like a stack price; kept out of walls/typicals
WASH_COLLAPSE_S = 60        # same seller + same price within 60s collapses to one sale (wash / bundle dump)
MIN_LEVEL_SELLERS = 3       # a clearing level or list ceiling needs ≥3 distinct sellers after collapse
WARN_VS_TYPICAL = 3.0       # WARNING (no cap) when the list is >3x the 24h exact-copy median, or a high cluster is
MAX_UNIT_PRICE = 2147483647 # signed 32-bit; overflow sale rows (e.g. 1e11) are dropped from medians
ALLOWED_SOURCES = {"feed", "feed_history", "item_listings"}   # anything else (manual entry) is dropped
CAUTION_RE = re.compile(r"\b(caution|manual)\b", re.I)          # [PAGE #5] manual scan entries labelled caution

# Change 6: profit per shop-slot-hour
MIN_SELL_HOURS = SCANNER_VISIT_MIN / 60.0 * 1.5   # [DEFAULT] floor of 15 min: nothing sells before a scanner sees it

# Change 7: supply wall
WALL_MAX_HOURS = 24.0        # [DEFAULT] skip a buy when the asks at or below our list price are more than a day of sell-through

# Change 8: patch lag and stock cap
STOCK_CAP_SHARE = 0.5        # [DEFAULT] hold+buy at most 50% of one day's exact-copy sell-through (min 1 unit)

FEE_PCT = 3
THIN_MIN_SALES_PER_DAY = 20   # one threshold for "thin": under 20 sales/day (CoS / Ryan 2026-12-07)
THIN_FILTER = SW.flag("THIN_FILTER")   # default ON: buy lists drop thin items; switches.json / THIN_FILTER=0 turns it off


def is_thin(per_day) -> bool:
    return per_day is None or per_day < THIN_MIN_SALES_PER_DAY


# ---------------------------------------------------------------- change 10: fee and break-even
def store_net(g) -> int:
    g = int(round(g))
    return g - (g * FEE_PCT // 100)


def break_even(cost) -> int:
    """Smallest list price g with store_net(g) >= cost (3% fee, floored)."""
    cost = int(math.ceil(cost))
    if cost <= 0:
        return 0
    g = int(math.ceil(cost / (1 - FEE_PCT / 100)))
    while g > 1 and store_net(g - 1) >= cost:
        g -= 1
    while store_net(g) < cost:
        g += 1
    return g


def clean_typical_24h(sales, now_ts=None):
    """Clean 24h exact-copy typical: typo-filtered, wash-collapsed median.

    Clean means the 24h window has a median and is level_supported (>=3 distinct
    sellers and no single-seller majority). Otherwise the window is THIN and
    typical is None (sell floor then uses break-even only).
    """
    st = sales_window_stats(sales, now_ts, 24, typo=True)
    thin = (
        st["median"] is None
        or st["n"] < TYPICAL_MIN_N
        or st["n_sellers"] < MIN_LEVEL_SELLERS
        or not st["supported"]
    )
    return dict(
        typical=None if thin else int(st["median"]),
        thin=thin,
        n=st["n"],
        n_raw=st["n_raw"],
        n_deduped=st["n_deduped"],
        n_sellers=st["n_sellers"],
        median=st["median"],
        supported=st["supported"],
    )


def apply_sell_floor(price, sales=None, now_ts=None, cost=0, pinned=False):
    """Raise a sell list to max(computed, clean 24h typical, break-even).

    Pins are left unchanged (bound 'pin'). If the 24h window is too thin for a
    clean typical, only the break-even floor applies and thin=True.
    bound is 'typical' or 'break-even' when that floor raised the price, else
    'none' (computed already cleared both floors) or 'pin'.
    """
    be = break_even(cost)
    typ = clean_typical_24h(sales, now_ts)
    typical = typ["typical"]
    thin = typ["thin"]
    computed = int(price) if price is not None else None
    if pinned:
        return dict(
            price=computed, bound="pin", typical24=typical, break_even=be,
            thin=thin, computed=computed, raised=False,
            n24=typ["n"], n24_sellers=typ["n_sellers"],
        )
    floor = computed
    bound = "none"
    if typical is not None and (floor is None or typical > floor):
        floor = typical
        bound = "typical"
    if be and (floor is None or be > floor):
        floor = be
        bound = "break-even"
    raised = floor is not None and computed is not None and floor > computed
    if floor is not None and computed is None:
        raised = True
    return dict(
        price=floor, bound=bound, typical24=typical, break_even=be,
        thin=thin, computed=computed, raised=raised,
        n24=typ["n"], n24_sellers=typ["n_sellers"],
    )


# ---------------------------------------------------------------- change 3: typical / thin
def thin_flag(n) -> str:
    if n is None or n == 0:
        return "NO SALES"
    if n < TYPICAL_MIN_N:
        return f"THIN n={n} (<{TYPICAL_MIN_N}: no typical)"
    if n < THIN_N:
        return f"THIN n={n}"
    return ""


def max_buy(resale) -> int | None:
    """ONE RULE: highest buy that still leaves positive profit at our resale after the 3% fee."""
    return None if not resale else store_net(resale) - 1


def resale(typical, cheapest_other_ask=None) -> int | None:
    """Backward-compatible undercut: typical, or 1 under the cheapest other clean ask if lower.

    New list-price rule is list_price() (walk down from typical to clear before the next relist).
    This helper stays for scroll_gamble speed estimates that only have a single comparable ask.
    """
    if typical is None:
        return None if cheapest_other_ask is None else max(1, int(cheapest_other_ask) - 1)
    if cheapest_other_ask is not None and cheapest_other_ask - 1 < typical:
        return max(1, int(cheapest_other_ask) - 1)
    return max(1, int(typical))


OUR_IGN = "Aramo"  # Ryan's shop; never treat his own rows as competing asks

# Shop slots (Ryan 2026-12-06 12:56 CET): 24 slots. Equips/weapons and ids in
# nonstack_items.json take one slot per unit; scrolls, ores and other stackables take one slot per stack.
SHOP_SLOTS = 24
NONSTACK_FILE = HERE / "nonstack_items.json"
EQUIP_CATS = {"equips", "weapons"}
EQUIP_ID_MIN, EQUIP_ID_MAX = 1_000_000, 1_999_999  # MapleStory equipment/weapon item-id range
_NONSTACK_IDS = None


def load_nonstack_ids():
    global _NONSTACK_IDS
    if _NONSTACK_IDS is not None:
        return _NONSTACK_IDS
    try:
        d = json.loads(NONSTACK_FILE.read_text())
        _NONSTACK_IDS = {int(x) for x in d.get("item_ids") or []}
    except Exception:
        _NONSTACK_IDS = set()
    return _NONSTACK_IDS


_NONSTACK_META = None


def _nonstack_meta():
    """Item ids that default to one slot per unit: NX items and anything named '... Coupon' (market.db, read-only)."""
    global _NONSTACK_META
    if _NONSTACK_META is None:
        _NONSTACK_META = set()
        try:
            import sqlite3
            con = sqlite3.connect("file:/workspace/maple/data/market.db?mode=ro", uri=True, timeout=10)
            for iid, nx, name in con.execute("select item_id, is_nx, name from items"):
                if nx or "coupon" in (name or "").lower():
                    _NONSTACK_META.add(int(iid))
            con.close()
        except Exception:
            pass
    return _NONSTACK_META


def is_stackable(iid, cat=None) -> bool:
    """Slots are counted per item. False (one slot per unit) for equips/weapons, item-id 1xxxxxx,
    nonstack_items.json ids, NX items and coupons. Only plain stackables (scrolls, ores, etc) share a slot."""
    try:
        iid = int(iid) if iid is not None else None
    except (TypeError, ValueError):
        iid = None
    if iid is not None and (iid in load_nonstack_ids() or iid in _nonstack_meta()):
        return False
    if cat in EQUIP_CATS:
        return False
    if not cat and iid is not None and EQUIP_ID_MIN <= iid <= EQUIP_ID_MAX:
        return False
    return True


def slot_count(iid, cat, qty) -> int:
    """Shop slots occupied by qty units: 1 per stack if stackable, else 1 per unit."""
    qty = max(0, int(qty or 0))
    if qty == 0:
        return 0
    return 1 if is_stackable(iid, cat) else qty


def lucky(price) -> int:
    """Shop-style list ending in 999 (or 99 if under 10,000), at or just under price."""
    x = float(price)
    if x < 0:
        return 0
    if x >= 10_000:
        return int(math.floor((x + 1) / 1_000) * 1_000 - 1)
    return max(0, int(math.floor((x + 1) / 100) * 100 - 1))


def lucky_list(price) -> int:
    """Snap a list ceiling at or just under price.

    Ends in 999 when that does not drop a full 1,000 below the raw value; otherwise keeps
    ...899 (so 14,899 stays 14,899, not 13,999). Under 10,000, ends in 99.
    """
    x = int(math.floor(float(price)))
    if x <= 0:
        return 0
    if x < 100:
        return x   # under 100 the 100-step snap gave 0 (2026-12-08 fix): keep 1-meso precision
    if x < 10_000:
        return max(0, (x + 1) // 100 * 100 - 1)
    n999 = (x + 1) // 1_000 * 1_000 - 1
    n899 = (x // 1_000) * 1_000 + 899
    if n899 > x:
        n899 -= 1_000
    return max(1, n999, n899)


def session_horizon_hours(now_ts=None):
    """Hours the upcoming (or current) relist session has until the next close-and-relist.

    If we are before the next 09:00/15:00/21:00 slot, the sheet is for that slot, so the
    horizon is the full window from that slot to the one after (6h daytime, 12h overnight).
    If we are already in a session (at or after a slot, before the next), it is the time
    remaining until the next slot. Matches the 6h window Ryan used for '79,999 clears 6 in ~4h'.

    Once-nightly mode (CoS 18:58 CET, Ryan 16:03): set env RELIST_HORIZON_H=24 and every
    caller uses that fixed horizon (one relist before bed, shop stays up ~24h).
    """
    _env = os.environ.get("RELIST_HORIZON_H")
    if _env:
        try:
            return max(MIN_SELL_HOURS, float(_env))
        except ValueError:
            pass
    now = datetime.fromtimestamp(now_ts or time.time(), BERLIN)
    slots = []
    for d in range(0, 3):
        for t in RELIST_TIMES_BERLIN:
            hh, mm = map(int, t.split(":"))
            slots.append((now + timedelta(days=d)).replace(hour=hh, minute=mm, second=0, microsecond=0))
    # The sheet is for the next close-and-relist. If we are within a minute after a slot,
    # that is the session we are listing into; otherwise it is the upcoming slot.
    just = [dt for dt in slots if timedelta(0) <= (now - dt) <= timedelta(minutes=1)]
    future = [dt for dt in slots if dt > now]
    if just:
        listing = just[-1]
        close = next(dt for dt in slots if dt > listing)
    elif len(future) >= 2:
        listing, close = future[0], future[1]
    else:
        return 6.0
    return max(MIN_SELL_HOURS, (close - listing).total_seconds() / 3600.0)


def hours_to_clear(asks_prices, list_price, qty, per_day):
    """Hours to sell our qty at list_price: (clean asks ≤ list + our qty) / sales-per-day × 24.
    Same sales-per-day source as the supply wall (sells_per_day)."""
    if list_price is None:
        return math.inf
    qty = max(1, int(qty))
    ahead = sum(1 for p in (asks_prices or []) if p is not None and p <= list_price)
    if per_day is None or per_day <= 0:
        return math.inf if (ahead + qty) else 0.0
    return (ahead + qty) / per_day * 24.0


def avg_slot_hours(asks_prices, list_price, qty, per_day):
    """Mean hours a shop slot is occupied while this stack sells (competitors at or below us first)."""
    if list_price is None:
        return math.inf
    qty = max(1, int(qty))
    ahead = sum(1 for p in (asks_prices or []) if p is not None and p <= list_price)
    if per_day is None or per_day <= 0:
        return math.inf if (ahead + qty) else MIN_SELL_HOURS
    return max(MIN_SELL_HOURS, (ahead + (qty + 1) / 2.0) / per_day * 24.0)


def percentile(xs, p=0.75) -> int | None:
    """Nearest-rank percentile: index = ceil(p * n) - 1. A quarter of sales sit at or above p75."""
    if not xs:
        return None
    xs = sorted(xs)
    i = min(len(xs) - 1, max(0, math.ceil(p * len(xs)) - 1))
    return int(xs[i])


def is_fast_coupon(iid=None, name=None, cat=None) -> bool:
    """Palette / beauty / exchange coupons: fast movers, 1h p75 when n≥5."""
    if iid is not None and iid in load_nonstack_ids():
        return True
    n = (name or "").lower()
    return "coupon" in n or "palette" in n



def parse_sale(s):
    """(t, p, seller_or_None) from a sale row: (t, p), (t, p, seller), (t, p, slots, stats[, owner]), or a dict.

    Prices outside 0..MAX_UNIT_PRICE (signed 32-bit overflow / missing) are dropped.
    """
    if s is None:
        return None, None, None
    if isinstance(s, dict):
        t = s.get("sold_at") if s.get("sold_at") is not None else s.get("t")
        p = s.get("unit_price") if s.get("unit_price") is not None else (s.get("price") if s.get("price") is not None else s.get("p"))
        seller = s.get("owner") if s.get("owner") not in (None, "") else s.get("seller")
        if seller == "":
            seller = None
    elif isinstance(s, (tuple, list)):
        if len(s) < 2:
            return None, None, None
        t, p = s[0], s[1]
        seller = None
        if len(s) == 3:
            third = s[2]
            if isinstance(third, str) or third is None:
                seller = third
        elif len(s) >= 5:
            fifth = s[4]
            if isinstance(fifth, str) or fifth is None:
                seller = fifth
        if seller == "":
            seller = None
    else:
        return None, None, None
    if t is None or p is None:
        return None, None, None
    t, p = int(t), int(p)
    if p < 0 or p > MAX_UNIT_PRICE:
        return None, None, None
    return t, p, seller


def collapse_wash_sales(sales):
    """Collapse same-seller, same-price sales within WASH_COLLAPSE_S into one sale (keep earliest t).

    Missing or null seller: each row is treated as its own seller (no collapse across them).
    Returns (rows, meta) where rows is a list of (t, p, seller) and meta records raw/deduped
    counts plus how many source rows had no seller.
    """
    raw = []
    missing = 0
    for i, s in enumerate(sales or []):
        t, p, seller = parse_sale(s)
        if t is None or p is None:
            continue
        if seller is None:
            missing += 1
            seller = f"__anon_{i}__"
        raw.append((int(t), int(p), seller))
    from collections import defaultdict
    groups = defaultdict(list)
    for t, p, seller in raw:
        groups[(seller, p)].append(t)
    out = []
    for (seller, p), times in groups.items():
        times.sort()
        cluster_start = times[0]
        last = times[0]
        def emit(t0, seller=seller, p=p):
            out.append((t0, p, seller))
        for t in times[1:]:
            if t - last <= WASH_COLLAPSE_S:
                last = t
                continue
            emit(cluster_start)
            cluster_start = last = t
        emit(cluster_start)
    out.sort(key=lambda r: r[0])
    meta = dict(raw_n=len(raw), deduped_n=len(out), missing_seller=missing)
    return out, meta


def typo_filter_sales(rows):
    """Drop sales under 50% of the set's median. rows: (t, p, seller)."""
    import statistics as _st
    xs = list(rows or [])
    if len(xs) < 2:
        return xs
    med = _st.median(p for _, p, _ in xs)
    return [r for r in xs if r[1] >= 0.5 * med]


def in_window(rows, now, hours):
    cut = now - hours * 3600
    return [r for r in rows if r[0] >= cut]


def distinct_sellers(rows):
    return {s for _, _, s in (rows or [])}


def seller_majority(rows):
    """True if one seller accounts for more than half of the deduped rows."""
    from collections import Counter
    xs = list(rows or [])
    if not xs:
        return False
    c = Counter(s for _, _, s in xs)
    return c.most_common(1)[0][1] > len(xs) / 2.0


def level_supported(rows) -> bool:
    """A price level is usable when it has ≥3 distinct sellers and no single-seller majority."""
    xs = list(rows or [])
    return len(distinct_sellers(xs)) >= MIN_LEVEL_SELLERS and not seller_majority(xs)


def detect_split_price(rows, median=None):
    """Two-cluster check: a high group >3x the median from <3 distinct sellers, vs a larger low group.

    Returns (is_split, priced_rows, info). When split, priced_rows is the lower high-volume group.
    """
    import statistics as _st
    xs = list(rows or [])
    if not xs:
        return False, xs, {}
    prices = [p for _, p, _ in xs]
    if median is None:
        median = _st.median(prices)
    if not median:
        return False, xs, {}
    cut = WARN_VS_TYPICAL * median
    high = [r for r in xs if r[1] > cut]
    low = [r for r in xs if r[1] <= cut]
    high_sellers = distinct_sellers(high)
    info = dict(
        median=int(median), cut=cut, n_high=len(high), n_low=len(low),
        high_sellers=len(high_sellers),
        high_prices=sorted({p for _, p, _ in high}, reverse=True)[:8],
    )
    if high and len(high_sellers) < MIN_LEVEL_SELLERS and len(low) > len(high):
        return True, low, info
    return False, xs, info


def sales_window_stats(sales, now_ts=None, hours=24, typo=True):
    """Collapsed (and optionally typo-filtered) stats for a lookback window."""
    import statistics as _st
    now = now_ts or time.time()
    raw_win = []
    for s in (sales or []):
        t, p, _seller = parse_sale(s)
        if t is not None and p is not None and t >= now - hours * 3600:
            raw_win.append((t, p))
    rows, meta = collapse_wash_sales(sales)
    win_deduped = in_window(rows, now, hours)
    win = typo_filter_sales(win_deduped) if typo else win_deduped
    prices = [p for _, p, _ in win]
    med = int(_st.median(prices)) if prices else None
    return dict(
        rows=win, prices=prices, median=med,
        n=len(win), n_raw=len(raw_win), n_deduped=len(win_deduped),
        n_sellers=len(distinct_sellers(win)),
        missing_seller=meta["missing_seller"],
        supported=level_supported(win),
        majority=seller_majority(win),
    )


def pricing_flags(list_price=None, median24=None, split=False, high_cluster=False):
    """WARNING / SPLIT-PRICE. Warnings only — they do not themselves cap the price.

    WARNING fires when the final list is >3x the 24h exact-copy median, or when a
    >3x high cluster was present (so a flagged candidate is re-checked from fresh sales
    before it is sent). SPLIT-PRICE means we priced from the lower high-volume group.
    """
    flags = []
    over = (list_price is not None and median24 and list_price > WARN_VS_TYPICAL * median24)
    if over or high_cluster:
        flags.append("WARNING")
    if split:
        flags.append("SPLIT-PRICE")
    return flags


def proposal_max_buy(median24):
    """Highest ask that still profits at the 24h exact-copy median after the floored 3% fee."""
    return max_buy(median24)


def proposal_ok(ask, median24, level_rows) -> tuple[bool, str]:
    """Buy-proposal gate (CoS 15:26): both (a) resale backed by 3 sellers / no majority, and
    (b) store_net(median24) - ask > 0."""
    if median24 is None:
        return False, "no 24h exact-copy median"
    if not level_supported(level_rows):
        nsel = len(distinct_sellers(level_rows))
        why = (f"{nsel} distinct seller(s) at the 24h median level" if nsel < MIN_LEVEL_SELLERS
               else "one seller has a majority of the 24h median level")
        return False, why
    if store_net(median24) - int(ask) <= 0:
        return False, f"no profit at 24h median {int(median24):,} (net {store_net(median24):,} - ask {int(ask):,})"
    return True, "ok"


def sales_ceiling(sales, now_ts=None, coupon=False, windows=None):
    """75th percentile ceiling of exact-copy completed sales, after wash-sale collapse.

    Default windows: 3h if n≥5, else 6h, else 24h (label the one used). Sales under 50% of
    that window's median are dropped as typos first. For coupons, prefer the 1h p75 when
    n≥5 (they move fast). A ceiling needs ≥3 distinct sellers and no single-seller majority;
    if the p75 level fails, walk down to the next observed price that passes; if none in the
    window, try the next wider window. When a window splits into a high cluster (>3x the
    median, <3 sellers) and a larger low group, price from the low group and flag SPLIT-PRICE.
    Overflow unit prices (> signed 32-bit) are dropped. Returns dict raw, lucky, window, n,
    plus n_raw, n_deduped, n_sellers, flags, split, or None.
    """
    import statistics as _st
    now = now_ts or time.time()
    collapsed, meta = collapse_wash_sales(sales)
    seq = list(windows) if windows else ((3, "3h"), (6, "6h"), (24, "24h"))
    if coupon:
        # 1h first for coupons whenever it qualifies; expected Palette 384,999 comes from 1h p75 385,444
        seq = [(1, "1h")] + [w for w in seq if w[0] != 1]

    def prepare(hours):
        raw_n = 0
        for s in (sales or []):
            t, p, _ = parse_sale(s)
            if t is not None and p is not None and t >= now - hours * 3600:
                raw_n += 1
        win = typo_filter_sales(in_window(collapsed, now, hours))
        med = _st.median([p for _, p, _ in win]) if win else None
        split, priced, info = detect_split_price(win, median=med)
        return dict(raw_n=raw_n, n_deduped=len(in_window(collapsed, now, hours)),
                    win=win, priced=priced, split=split, split_info=info, med=med)

    def supported_p75(priced):
        if len(priced) < 5:
            return None
        raw = percentile([p for _, p, _ in priced], 0.75)
        if raw is None:
            return None
        levels = sorted({p for _, p, _ in priced if p <= raw}, reverse=True)
        for p in levels:
            at = [r for r in priced if r[1] >= p]
            if level_supported(at):
                return p, len(priced), len(distinct_sellers(at)), at
        return None

    chosen = None
    for hours, label in seq:
        prep = prepare(hours)
        got = supported_p75(prep["priced"])
        if not got:
            continue
        raw, n, n_at, _at = got
        flags = pricing_flags(lucky_list(raw), None, split=prep["split"], high_cluster=prep["split"])
        chosen = dict(raw=raw, lucky=lucky_list(raw), window=label, n=n,
                      n_raw=prep["raw_n"], n_deduped=prep["n_deduped"], n_sellers=n_at,
                      flags=flags, split=prep["split"], split_info=prep["split_info"],
                      missing_seller=meta["missing_seller"])
        break
    return chosen


def list_price(typical, asks_prices=None, qty=1, per_day=0, now_ts=None, ceiling=None, sales=None, coupon=False, **_unused):
    """Highest list at or below the p75 ceiling that should clear before the next relist.

    Ceiling = lucky_list(exact-copy 75th percentile): 3h if n≥5, else 6h, else 24h (1h first
    for coupons when n≥5). Walk down from that ceiling through 1-under each live clean ask,
    only as far as needed for hours_to_clear to fit the session horizon (6h by day, 12h
    overnight). Falls back to typical (median) only when no p75 window exists.
    Returns dict: price, hours, horizon_h, reason, start, ceiling, ceil_window, ceil_n.
    CoS 2026-12-06 13:17 CET — do not replace with a different ceiling without a new CoS.
    """
    asks = [int(p) for p in (asks_prices or []) if p is not None and 0 <= int(p) <= MAX_UNIT_PRICE]
    qty = max(1, int(qty or 1))
    horizon = session_horizon_hours(now_ts)
    now = now_ts or time.time()
    st24 = sales_window_stats(sales, now, 24, typo=True) if sales is not None else None
    median24 = (st24 or {}).get("median")
    ceil = ceiling if isinstance(ceiling, dict) else None
    if ceil is None and sales is not None:
        ceil = sales_ceiling(sales, now_ts, coupon=coupon)
    if ceil is None and typical is not None:
        ceil = dict(raw=int(typical), lucky=lucky_list(typical), window="typical", n=None)

    start = None
    ceil_lab = ""
    if ceil and ceil.get("lucky"):
        start = max(1, int(ceil["lucky"]))
        nbit = f" n={ceil['n']}" if ceil.get("n") is not None else ""
        ceil_lab = f"p75 {start:,} ({ceil.get('window') or '?'}{nbit})"
    elif typical is not None:
        start = max(1, lucky_list(typical))
        ceil_lab = f"typical {start:,} (no p75 window with n≥5)"

    split = bool((ceil or {}).get("split"))
    high_cluster = split

    def pack(price, hours, reason, **extra):
        flags = pricing_flags(price, median24, split=split, high_cluster=high_cluster)
        d = dict(price=price, hours=hours, horizon_h=horizon, reason=reason, start=start,
                 ceiling=start, ceil_window=(ceil or {}).get("window"), ceil_n=(ceil or {}).get("n"),
                 ceil_raw=(ceil or {}).get("raw"), ceil_label=ceil_lab,
                 flags=flags, warning="WARNING" in flags, split=split,
                 median24=median24,
                 n24_raw=(st24 or {}).get("n_raw"), n24_deduped=(st24 or {}).get("n_deduped"),
                 n24_sellers=(st24 or {}).get("n_sellers"),
                 n_raw=(ceil or {}).get("n_raw"), n_deduped=(ceil or {}).get("n_deduped"),
                 n_sellers=(ceil or {}).get("n_sellers"),
                 split_info=(ceil or {}).get("split_info"),
                 missing_seller=(ceil or {}).get("missing_seller") or (st24 or {}).get("missing_seller") or 0)
        d.update(extra)
        return d

    if per_day is None or per_day <= 0:
        if start is not None:
            return pack(start, math.inf, f"no exact-copy sell-through; stay at {ceil_lab}")
        if asks:
            px = max(1, min(asks) - 1)
            return pack(px, math.inf, "no sales and no ceiling; 1 under the cheapest clean ask")
        return pack(None, None, "no ceiling, no live asks, no sell-through")

    cands = set()
    if start is not None:
        cands.add(start)
    for p in asks:
        u = max(1, p - 1)
        if start is None or u < start:
            cands.add(u)
    if not cands:
        return pack(None, None, "no ceiling and no live asks")

    ordered = sorted(cands, reverse=True)
    picked = None
    start_hours = hours_to_clear(asks, start, qty, per_day) if start is not None else None
    for px in ordered:
        h = hours_to_clear(asks, px, qty, per_day)
        if h <= horizon:
            picked = (px, h)
            break
    if picked:
        px, h = picked
        if start is not None and px == start:
            reason = (f"{ceil_lab} clears in {hrs_txt(h)} "
                      f"(horizon {hrs_txt(horizon)} until next relist)")
        elif start is not None:
            reason = (f"undercut to {px:,} to clear in {hrs_txt(h)} before next relist "
                      f"({hrs_txt(horizon)} horizon); {ceil_lab} would take {hrs_txt(start_hours)}")
        else:
            reason = f"1 under a live ask at {px:,}, clears in {hrs_txt(h)} ({hrs_txt(horizon)} horizon)"
        return pack(px, h, reason)

    px = min(ordered)
    h = hours_to_clear(asks, px, qty, per_day)
    if start is not None and px == start:
        reason = (f"even {ceil_lab} takes {hrs_txt(h)} vs {hrs_txt(horizon)} horizon; "
                  "no lower live undercut clears in time; listed as far as we can go without leaving the book")
    else:
        reason = (f"even 1 under the cheapest clean ask ({px:,}) takes {hrs_txt(h)} "
                  f"vs {hrs_txt(horizon)} horizon; {ceil_lab or 'no ceiling'}; "
                  "listed as far as we can go without leaving the book")
    return pack(px, h, reason)


def model_value(theory=None, thin_median=None, thin_n=0):
    """Value for a state with fewer than 3 exact sales.
    Returns (value or None, source label). Same-roll sales win over math when any exist."""
    disc = None if theory is None else THEORY_DISCOUNT * theory
    if thin_median is not None and thin_n:
        v = THIN_SAMEROLL_FACTOR * thin_median
        return v, f"same-roll n={thin_n} x{THIN_SAMEROLL_FACTOR:.2f}"
    if disc is not None:
        return disc, f"math only x{THEORY_DISCOUNT:.2f} of theory {int(theory):,}"
    return None, "no sales, no theory"


def risk_capped(cost, model_mass) -> bool:
    """True when a play leans on states without a typical (n<3, incl. n=0) for >= MODEL_MASS_LIMIT of outcomes and spends over N0_RISK_CAP."""
    return model_mass >= MODEL_MASS_LIMIT and cost > N0_RISK_CAP


# ---------------------------------------------------------------- change 6 / 7: speed, wall, profit per slot-hour
def sells_per_day(n24=0, n72=0, n_hist=0, hist_days=None):
    """Exact-copy sell-through per day: 72h if it has >=3 sales, else 24h, else the long history."""
    if n72 and n72 >= 3:
        return n72 / 3.0
    if n24:
        return float(n24)
    if n_hist and hist_days:
        return n_hist / max(1.0, hist_days)
    return 0.0


def wall(asks_prices, list_price, per_day):
    """Supply wall: live competing asks at or below our list price, and the hours of sell-through they represent."""
    cnt = sum(1 for p in asks_prices if p is not None and p <= list_price)
    hrs = (cnt / (per_day / 24.0)) if per_day > 0 else (math.inf if cnt else 0.0)
    return cnt, hrs


def hours_to_sell(asks_ahead, per_day):
    """Expected hours until our unit sells: everything priced under us sells first, then us."""
    if per_day <= 0:
        return math.inf
    return max(MIN_SELL_HOURS, (asks_ahead + 1) / (per_day / 24.0))


def profit_per_slot_hour(profit, hours):
    if profit is None or hours is None:
        return None
    if hours == math.inf:
        return 0.0 if profit > 0 else float(profit)
    return profit / max(MIN_SELL_HOURS, hours)


def wall_txt(cnt, hrs):
    h = "∞" if hrs == math.inf else (f"{hrs:.1f}h" if hrs < 100 else f"{hrs:.0f}h")
    thick = " THICK" if hrs > WALL_MAX_HOURS else ""
    return f"{cnt} ≤ list ({h}){thick}"


def hrs_txt(h):
    if h is None:
        return "—"
    if h == math.inf:
        return "never (0 sales)"
    return f"{h * 60:.0f} min" if h < 1 else (f"{h:.1f} h" if h < 48 else f"{h / 24:.1f} d")


def stock_cap(per_day) -> int:
    return max(1, int(math.floor(STOCK_CAP_SHARE * per_day)))


# ---------------------------------------------------------------- change 4: relist schedule
def relist_schedule(now_ts=None):
    now = datetime.fromtimestamp(now_ts or time.time(), BERLIN)
    out = []
    for d in (0, 1):
        for t in RELIST_TIMES_BERLIN:
            hh, mm = map(int, t.split(":"))
            dt = (now + timedelta(days=d)).replace(hour=hh, minute=mm, second=0, microsecond=0)
            if dt > now:
                out.append(dt)
    return out[:3]


def relist_text(now_ts=None):
    nxt = relist_schedule(now_ts)
    s = ", ".join(dt.strftime("%a %H:%M") for dt in nxt)
    return (f"Close shop and relist everything {len(RELIST_TIMES_BERLIN)}x a day at "
            f"{' / '.join(RELIST_TIMES_BERLIN)} Berlin (09:00 + 21:00 is the minimum pair); next: {s}. "
            f"Order the 24 items by price (highest first) when you reopen, so the cheapest sit together on page one. "
            f"A scanner sees the shop ~{SCANNER_VISIT_MIN} min after reopening. Don't chase every undercut between relists.")


# ---------------------------------------------------------------- change 8: patch lag
def load_patches():
    try:
        return json.loads(PATCH_FILE.read_text())
    except Exception:
        return {"past": [], "upcoming": [], "stable_hours": 72, "top_scrolled_extra_days": 14, "_missing": True}


def patch_status(now_ts=None):
    now = now_ts or time.time()
    cfg = load_patches()
    past = []
    for p in cfg.get("past", []):
        try:
            past.append((datetime.fromisoformat(p["at"]).timestamp(), p))
        except Exception:
            pass
    past.sort(key=lambda x: x[0])
    stable_h = cfg.get("stable_hours", 72)
    extra_d = cfg.get("top_scrolled_extra_days", 14)
    last_ts, last = (past[-1] if past else (None, None))
    since_h = (now - last_ts) / 3600 if last_ts else None
    stable = since_h is None or since_h >= stable_h
    top_ts = max((t for t, p in past if p.get("top_scrolled")), default=None)
    top_settling = bool(top_ts and now - top_ts < stable_h * 3600 + extra_d * DAY)
    up = []
    for u in cfg.get("upcoming", []):
        try:
            if u.get("at"):
                ts = datetime.fromisoformat(u["at"]).timestamp()
            else:
                ts = datetime.fromisoformat(u["date"]).replace(tzinfo=BERLIN).timestamp()
        except Exception:
            continue
        if ts > now - DAY:
            up.append((ts, u))
    up.sort(key=lambda x: x[0])
    return dict(empty=not past, missing=cfg.get("_missing", False), last=last, last_ts=last_ts, since_h=since_h,
                stable=stable, stable_h=stable_h, top_settling=top_settling, top_ts=top_ts, extra_d=extra_d,
                upcoming=up)


def patch_text(ps, now_ts=None):
    now = now_ts or time.time()
    if ps["missing"] or ps["empty"]:
        return "PATCH DATES: patch_dates.json missing/empty — stability unknown, add patches."
    last = ps["last"]
    s = (f"Last patch {datetime.fromtimestamp(ps['last_ts'], BERLIN):%a %d %b %H:%M} ({last['what']}), "
         f"{ps['since_h']:.0f} h ago: prices {'STABLE (>72 h)' if ps['stable'] else 'NOT STABLE yet (<72 h): buy only fast sellers, no stock building'}.")
    if ps["top_settling"]:
        s += " Top-scrolled copies may still be settling (patch + 72 h + 14 d)."
    for ts, u in ps["upcoming"][:2]:
        d = (ts - now) / DAY
        s += (f" NEXT: {u['date'] if not u.get('at') else datetime.fromtimestamp(ts, BERLIN):} {u['what'][:60]}"
              f" in ~{d:.1f} d — trim stock before it; anything still listed then is re-priced 72 h later.")
    return s


def patch_hold_risk(hours_to_sell_v, ps, now_ts=None):
    """Flag a buy whose expected sell time runs past the next known patch."""
    now = now_ts or time.time()
    if not ps["upcoming"] or hours_to_sell_v in (None, math.inf):
        return "PATCH: sells after next patch" if ps["upcoming"] and hours_to_sell_v == math.inf else ""
    ts = ps["upcoming"][0][0]
    return "PATCH: sells after next patch" if now + hours_to_sell_v * 3600 > ts else ""


# ---------------------------------------------------------------- change 5: dirty asks
_CONF = str.maketrans({"’": "'", "‘": "'", "`": "'", "–": "-", "—": "-"})


def _canon(s):
    s = unicodedata.normalize("NFKC", (s or "")).translate(_CONF)
    return re.sub(r"\s+", " ", s).strip().lower()


def lookalike(listing_name, canonical) -> str:
    """Listing name differs from the item's canonical name, or uses non-ASCII lookalike letters."""
    if not listing_name or not canonical:
        return ""
    a, b = _canon(listing_name), _canon(canonical)
    if a != b:
        return f"name '{listing_name}' ≠ item '{canonical}'"
    if any(ord(ch) > 127 for ch in listing_name.translate(_CONF)) and not any(ord(ch) > 127 for ch in canonical.translate(_CONF)):
        return f"non-ASCII lookalike name '{listing_name}'"
    return ""


def norm_stats(st):
    return frozenset((k, v) for k, v in (st or {}).items()
                     if k != "slots" and isinstance(v, (int, float)) and v != 0)


class DirtyFilter:
    """Change 5. Works on ask dicts with keys: item_id, price (unit), total, per_bundle, qty, slots, st,
    owner, shop, title, name, source, first_seen. Call .reasons(ask, canonical_name, sold_median)."""

    def __init__(self, con, now=None, item_ids=None):
        self.con = con
        self.now = now or int(time.time())
        self.item_ids = set(item_ids) if item_ids is not None else None
        self._rescan = None
        self.cat = {r[0]: (r[1], r[2]) for r in con.execute("select item_id, category, subcategory from items")}

    def stackable(self, iid):
        c, sub = self.cat.get(iid, (None, None))
        return c in ("use", "etc") or (c == "ammo" and sub != "stars")

    def _load_rescan(self):
        """(owner, item_id, slots, stats) groups that showed: a short-lived low ask, gone without a sale by that
        owner of that item, then the same copy relisted by the same owner >=1.5x higher within 6h."""
        t0 = self.now - RESCAN_LOOKBACK_H * 3600
        q = ("select owner,item_id,slots,stats,unit_price,first_seen,last_seen from listings "
             "where last_seen>=? and unit_price>0 and unit_price BETWEEN 0 AND 2147483647")
        rows = self.con.execute(q, (t0,)).fetchall()
        sold = {(o, i) for o, i in self.con.execute(
            "select owner,item_id from sales where sold_at>=?", (t0,))}
        by = defaultdict(list)
        for o, i, sl, s, p, fs, ls in rows:
            if self.item_ids is not None and i not in self.item_ids:
                continue
            try:
                st = json.loads(s) if s else {}
            except Exception:
                st = {}
            by[(o, i, sl, norm_stats(st))].append((p, fs or ls, ls))
        flagged = {}
        for k, v in by.items():
            if (k[0], k[1]) in sold or len(v) < 2:
                continue
            v.sort(key=lambda r: r[1])
            for p, fs, ls in v:
                if ls > self.now - 30 * 60:
                    continue          # still live: not a vanished low row
                if ls - fs > RESCAN_MAX_LIFE_MIN * 60:
                    continue
                hi = [pp for pp, ffs, lls in v if ls - 120 <= ffs <= ls + RESCAN_RELIST_H * 3600 and pp >= RESCAN_UP_RATIO * p]
                if hi:
                    flagged[k] = (p, min(hi))
                    break
        self._rescan = flagged

    def reasons(self, a, canonical=None, sold_median=None, shop_rows=None):
        r = []
        src = a.get("source")
        if src and src not in ALLOWED_SOURCES:
            r.append(f"manual/unknown source '{src}'")
        if CAUTION_RE.search(a.get("title") or "") or CAUTION_RE.search(a.get("name") or ""):
            r.append("caution/manual label")
        lk = lookalike(a.get("name"), canonical)
        if lk:
            r.append("lookalike: " + lk)
        tot, pb, up = a.get("total"), a.get("per_bundle") or 1, a.get("price")
        if tot is not None and up is not None and abs(up * pb - tot) > STACK_ABS_TOL * max(1, pb):
            r.append(f"stack mismatch: unit {up:,.0f} x bundle {pb} ≠ price {tot:,}")
        if pb == 1 and sold_median and up and self.stackable(a.get("item_id")) and up >= STACK_SINGLE_X * sold_median:
            r.append(f"single priced like a stack ({up / sold_median:.0f}x the sold median)")
        if shop_rows:
            k0 = norm_stats(a.get("st"))
            same = [x for x in shop_rows if x is not a and x.get("slots") == a.get("slots") and norm_stats(x.get("st")) == k0]
            if same and up and max(x["price"] for x in same) >= BAIT_RATIO * up:
                hi = max(x["price"] for x in same)
                n_hi = sum(1 for x in same if x["price"] >= BAIT_RATIO * up)
                n_lo = 1 + sum(1 for x in same if x["price"] <= 1.5 * up)
                # a lone cheap row next to identical 10x row(s) is the bait; many cheap rows + one 10x row is a real stock
                if n_lo <= n_hi:
                    r.append(f"bait pair: same shop has the identical copy at {hi:,} ({hi / up:.0f}x)")
        if self._rescan is None:
            self._rescan = {}
            self._load_rescan()
        k = (a.get("owner"), a.get("item_id"), a.get("slots"), norm_stats(a.get("st")))
        if k in self._rescan:
            lo, hi = self._rescan[k]
            if up and up < hi / RESCAN_UP_RATIO * 1.0001 + 1:
                r.append(f"rescan pattern: seller showed {lo:,} briefly then relisted at {hi:,} (48h)")
        return r


def apply_dirty(live, con, items_name, sold_median_fn=None, now=None):
    """Filter a {item_id: [ask, ...]} live map in place style; returns (clean_map, dropped_list).
    sold_median_fn(iid, ask) -> median or None (for the stack check)."""
    df = DirtyFilter(con, now, item_ids=list(live.keys()))
    shop_groups = defaultdict(list)
    for iid, asks in live.items():
        for a in asks:
            a.setdefault("item_id", iid)
            shop_groups[(a.get("shop"), iid)].append(a)
    clean, dropped = {}, []
    for iid, asks in live.items():
        keep = []
        for a in asks:
            med = sold_median_fn(iid, a) if sold_median_fn else None
            rs = df.reasons(a, items_name.get(iid), med, shop_groups[(a.get("shop"), iid)])
            if rs:
                a["dirty_reason"] = "; ".join(rs)
                dropped.append(a)
            else:
                keep.append(a)
        clean[iid] = keep
    return clean, dropped


if __name__ == "__main__":
    import sys
    print("break_even(100000) =", break_even(100000), "-> store_net", store_net(break_even(100000)))
    ps = patch_status()
    print(patch_text(ps))
    print(relist_text())
