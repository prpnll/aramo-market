"""Shared library for the WINDIA market collector (mesos.watch API).

Security: the API token is loaded via alerts/token_loader.py (env MESOS_WATCH_TOKEN first,
then the 0600 file /workspace/maple/private/mesos_watch_token.txt), sent only
in the Authorization header, and never logged, printed or stored. Nothing in this
module writes to /v1/alerts (Alert Manager owns alerts).
"""
import hashlib, json, os, sqlite3, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
BASE_URL = os.environ.get("MW_BASE_URL", "https://api.mesos.watch")
DB_PATH = os.environ.get("MW_DB", "/workspace/maple/data/market.db")
WORLD = "windia"            # hard-coded: this collector stores WINDIA only
SCHEMA_VERSION = 5

# ---- budget / cadence config (overridable via config table, key -> value) ----
DEFAULTS = {
    # daily_limit_fallback is ONLY used before the first market-call header arrives.
    # The live limit is always X-RateLimit-Daily-Limit from the server (Tycoon 5,000 + add-ons).
    "daily_limit_fallback": 18000,
    "reserve_calls": 1500,          # held for on-demand pulls; below this, feed goes minimal (does not stop)
    "feed_hard_stop_calls": 50,     # only here does the newest-listings feed itself pause
    "feed_min_interval_s": 600,     # below reserve: newest feed every 10 min
    "feed_min_pages": 2,            # below reserve: 1-2 pages per poll
    "minute_cap": 45,               # our own per-minute cap (server: 60/token, shared w/ other bots)
    "feed_interval_s": 120,         # 2 min when volume justifies near-full coverage
    "feed_interval_max_s": 300,     # Chief's 5-min cadence is the floor (don't go slower, except maintenance)
    "feed_page_limit": 150,
    "feed_max_pages_per_poll": 27,  # 12 * 18000/8000
    "feed_daily_cap": 8640,         # 3840 * 18000/8000; full coverage is still ~3840, extra is catch-up headroom
    "prices_interval_s": 900,
    "prices_days": "30,7",
    "backfill_daily_cap": 0,        # 0 = use leftover (limit - feed_cap - prices_day - reserve)
    "backfill_sales_days": 90,
    "feed_history_daily_cap": 0,    # paused while sales+item_listings backfill is outstanding
    "stale_feed_minutes": 15,
    "watchdog_stale_feed_s": 1800,  # live process, no feed poll for 30 min -> unhealthy
    "recurring_interval_s": 3600,           # Aramo store + alert-item refresh cadence
    "recurring_tight_interval_s": 10800,    # alert group cadence while the day's budget is too tight for the feed
    "recurring_daily_cap": 3375,            # 1500 * 18000/8000; Aramo store + alert-item refresh together
    "recurring_sales_max_pages": 8,
    "recurring_listings_max_pages": 3,
    "recurring_sold_keep_days": 1,          # keep sales-only refresh for ledger SOLD rows this many days back
    "recurring_ledger_path": "/workspace/maple/ledger.csv",
    "recurring_awaylog_path": "/workspace/maple/briefs/away-log.md",
    "recurring_alert_labels_path": "/workspace/maple/alerts/labels.json",
    "recurring_seller": "Aramo",
    "watchlist_auto_size": 60,
    "watchlist_auto_min_listings": 1500,
    "http500_retries": 3,
    "http500_backoff_s": "20,60,120",
    "sales_page_safety": 250,
    "historian_listings_interval_s": 86400,
    "historian_listings_max_pages": 3,
    # Historian hourly current-listings snapshot trial (top 20 scrolls + top 20 NX).
    # Separate job group from Aramo/alert recurring; own daily cap, not under recurring_daily_cap.
    "historian_snap_interval_s": 3600,
    "historian_snap_daily_cap": 1600,
    "historian_snap_max_pages": 4,
    "historian_snap_top_n": 20,
    "historian_snap_thin_n": 10,
    "historian_snap_thin_remaining": 3000,  # below this remaining, snapshot top 10 each
    "historian_snap_skip_remaining": 1500,  # below this remaining, skip the pass entirely
    "historian_snap_until_ts": 1796947200,  # 2026-12-11 01:00 CET (UTC+1)
    "historian_snap_until": "2026-12-11 01:00 CET",
    "request_requeue_max": 8,
    "feed_catchup_max_pages": 80,
    # Market-wide sales tape (watchlist + other stored items): incremental sales on a schedule, own cap.
    "watchlist_sales_daily_cap": 4400,      # calls/day for groups 'watchlist' + 'tape' together (not under recurring_daily_cap)
    "wl_hot_rate_per_day": 24,              # >= this many sales/day: pull hourly
    "wl_thin_interval_s": 7200,             # watchlist items below the hot rate: every 2 h (stay inside the 3 h stale limit)
    "tape_interval_s": 14400,               # non-watchlist stored items: every 4 h
    "tape_thin_rate_per_day": 4,
    "tape_thin_interval_s": 43200,          # non-watchlist items under 4 sales/day: every 12 h
    "tape_max_age_days": 7,                 # tape = non-watchlist items with a stored sale this recent
    "watchlist_sales_max_pages": 8,         # pages per item per normal pass
    "watchlist_catchup_max_pages": 40,      # pages per item when the item is >3 h behind or has no stored sales
    "watchlist_first_look_days": 2,         # first pull for an item with no stored sales
    "stale_sales_s": 10800,                 # watchdog: watchlist item sales pull older than this -> stale_sales flag
}

ALLOWED_ENDPOINT_PREFIXES = ("/v1/prices", "/v1/items/", "/v1/listings", "/v1/smegas", "/v1/credits")



def ensure_mesos_token() -> str:
    """Load MESOS_WATCH_TOKEN from the env or the 0600 file, via Alert Manager's token_loader.
    Never logs or returns the value to a caller that prints it; Client keeps it private."""
    alerts = "/workspace/maple/alerts"
    if alerts not in sys.path:
        sys.path.insert(0, alerts)
    from token_loader import ensure_token
    return ensure_token()


def lean_until(con):
    v = kv_get(con, "lean_until_ts")
    try:
        return int(v) if v else 0
    except (TypeError, ValueError):
        return 0


def lean_active(con) -> bool:
    u = lean_until(con)
    return bool(u and now() < u)


def now() -> int:
    return int(time.time())


def berlin(ts) -> str:
    if ts is None:
        return "-"
    return datetime.fromtimestamp(int(ts), BERLIN).strftime("%Y-%m-%d %H:%M:%S %Z")


def quota_day(ts=None) -> str:
    """mesos.watch daily quota resets 00:00 UTC (=01:00 Berlin CET / 02:00 CEST)."""
    return datetime.fromtimestamp(ts or time.time(), timezone.utc).strftime("%Y-%m-%d")


def next_reset_ts(ts=None) -> int:
    t = int(ts or time.time())
    return (t // 86400 + 1) * 86400


def stats_key(stats) -> str:
    if not stats:
        return ""
    s = json.dumps(stats, sort_keys=True, separators=(",", ":"))
    return hashlib.sha1(s.encode()).hexdigest()[:16]


def num_or_none(v):
    """API-DOCS-1206: a price/count/stat that is not a real number (e.g. 'too few sales (2)', '? slots', None,
    a roll-range object) is never a number. Returns int/float, or None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        try:
            f = float(v.replace(",", "").strip())
            return int(f) if f.is_integer() else f
        except ValueError:
            return None
    return None


def slots_of(stats):
    """-> (slots_int_or_None, slots_unknown_flag). '? slots' / non-numeric slots -> (None, 1), never a count."""
    if not isinstance(stats, dict) or "slots" not in stats:
        return None, 0
    n = num_or_none(stats.get("slots"))
    return (int(n) if n is not None else None), (0 if n is not None else 1)


def split_typical(v):
    """typical may be a number, null, text like 'too few sales (2)', or an object with a roll range.
    -> (typical_number_or_None, flag_text_or_None, roll_min, roll_max)"""
    if v is None:
        return None, None, None, None
    n = num_or_none(v)
    if n is not None:
        return n, None, None, None
    if isinstance(v, dict):
        t = None
        for k in ("typical", "median", "price", "value"):
            t = num_or_none(v.get(k))
            if t is not None:
                break
        lo = hi = None
        rng = v.get("range") or v.get("roll_range")
        if isinstance(rng, (list, tuple)) and len(rng) == 2:
            lo, hi = num_or_none(rng[0]), num_or_none(rng[1])
        else:
            lo = num_or_none(v.get("min", v.get("low")))
            hi = num_or_none(v.get("max", v.get("high")))
        return t, (None if t is not None else json.dumps(v, sort_keys=True)[:200]), lo, hi
    return None, str(v)[:200], None, None


# Exact-copy identity (change 1 / AM-30). Typical needs >= MIN_COPY_SALES sales of that
# copy; clean and scrolled sales are never pooled (slots left is part of the key).
MIN_COPY_SALES = 3

# Overflow / garbage prices (signed 32-bit max). Rows above this stay in sales/listings
# (ingest stores them raw) but must never enter typicals, medians, cheapest or ranks.
# Other bots can read the sales_clean / listings_clean views.
MAX_SANE_PRICE = 2147483647
SANE_UNIT_SQL = f"unit_price BETWEEN 0 AND {MAX_SANE_PRICE}"
SANE_LISTING_SQL = (
    f"unit_price BETWEEN 0 AND {MAX_SANE_PRICE} AND price BETWEEN 0 AND {MAX_SANE_PRICE}"
)


def is_sane_price(v):
    n = num_or_none(v)
    return n is not None and 0 <= n <= MAX_SANE_PRICE


def is_overflow_price(v):
    """True when a numeric price is present and outside 0..MAX_SANE_PRICE (not missing)."""
    n = num_or_none(v)
    return n is not None and (n < 0 or n > MAX_SANE_PRICE)


_overflow_ingest = {"sales": 0, "listings": 0}
_burst_ingest = {"groups": 0, "extra_rows": 0}


def begin_overflow_pass():
    _overflow_ingest["sales"] = 0
    _overflow_ingest["listings"] = 0
    _burst_ingest["groups"] = 0
    _burst_ingest["extra_rows"] = 0


def overflow_counts():
    return dict(_overflow_ingest)


def take_overflow_note():
    """If new overflow rows or same-second sale bursts were stored this pass, return a log fragment and reset."""
    s, l = _overflow_ingest["sales"], _overflow_ingest["listings"]
    bg, br = _burst_ingest["groups"], _burst_ingest["extra_rows"]
    _overflow_ingest["sales"] = 0
    _overflow_ingest["listings"] = 0
    _burst_ingest["groups"] = 0
    _burst_ingest["extra_rows"] = 0
    parts = []
    if s or l:
        parts.append(f"overflow_new sales={s} listings={l} (stored raw)")
    if bg:
        parts.append(f"sale_bursts groups={bg} extra_rows={br} (stored raw)")
    return (" " + "; ".join(parts)) if parts else ""


def _flag_new_overflow(kind, *values, fresh=False):
    if not fresh:
        return
    if any(is_overflow_price(v) for v in values):
        _overflow_ingest[kind] = _overflow_ingest.get(kind, 0) + 1


# Fold tooltip / API aliases onto the names used in sales.stats.
COPY_STAT_ALIASES = {
    "crit": "crit_rate", "critrate": "crit_rate", "crit_rate": "crit_rate",
    "critdamage": "crit_damage", "crit_damage": "crit_damage",
    "crit_dmg": "crit_damage", "critdmg": "crit_damage",
    "wdef": "wdef", "w.def": "wdef",
    "mdef": "mdef", "m.def": "mdef",
    "hp": "hp", "mp": "mp", "slots": "slots",
}

# Every shown equip stat observed on sales/listings, plus slots left.
COPY_STATS = (
    "str", "dex", "int", "luk",
    "watk", "matk",
    "acc", "avoid", "speed", "jump",
    "crit_rate", "crit_damage",
    "wdef", "mdef", "hp", "mp",
    "slots",
)
_COPY_STATS_SET = frozenset(COPY_STATS)
_COPY_META = frozenset({
    "name", "id", "item_id", "item", "price", "typical", "sales", "days",
    "world", "owner", "title", "shop_id",
})


def _canon_stat_name(k):
    """Fold aliases and case/punctuation; keep unknown non-meta names so they stay in the key."""
    if not isinstance(k, str):
        return None
    folded = k.strip().lower().replace(" ", "").replace(".", "")
    if not folded or folded in _COPY_META:
        return None
    return COPY_STAT_ALIASES.get(folded, folded)


def normalize_copy_stats(stats):
    """Canonical exact-copy stats: every shown stat present on the copy, aliases folded.
    Non-slot zeros are treated as absent (the API omits them). slots=0 is kept
    (fully scrolled). Unknown / non-numeric slots are recorded as None (slots:?), never as 0.
    Extra unknown numeric stats are kept so two different copies cannot collapse."""
    if not isinstance(stats, dict):
        return {}
    out = {}
    slots_unknown = False
    for k, v in stats.items():
        nk = _canon_stat_name(k)
        if not nk:
            continue
        if nk == "slots":
            n = num_or_none(v)
            if n is None:
                slots_unknown = True
            else:
                out["slots"] = int(n)
            continue
        n = num_or_none(v)
        if n is None or n == 0:
            continue
        out[nk] = int(n) if isinstance(n, float) and float(n).is_integer() else n
    if slots_unknown and "slots" not in out:
        out["slots"] = None
    return out


def copy_asked(stats) -> str:
    """stats= / price_copy.asked string for one exact copy. slots:? when slots are
    unknown, so those rows never share a key with a known slot count (clean or scrolled)."""
    d = normalize_copy_stats(stats)
    parts = []
    for k in sorted(d):
        if k == "slots" and d[k] is None:
            parts.append("slots:?")
        else:
            parts.append(f"{k}:{d[k]}")
    return ",".join(parts)


def copy_key(stats, max_slots=None) -> str:
    """Exact-copy identity: every shown stat plus slots left.
    When max_slots is known, also tags scrolled=0/1 so a clean full-slot copy and a
    scrolled copy cannot pool even if a caller dropped slots from the stats dict.
    When max_slots is unknown, slots left still distinguishes them (and slots:?
    never merges with a numeric slot count)."""
    asked = copy_asked(stats)
    if max_slots is None:
        return asked
    d = normalize_copy_stats(stats)
    n = d.get("slots")
    if n is None:
        tag = "scrolled:?"
    else:
        tag = "scrolled:1" if int(n) < int(max_slots) else "scrolled:0"
    return asked + ("," if asked else "") + tag


def same_copy(a, b, max_slots=None) -> bool:
    return copy_key(a, max_slots) == copy_key(b, max_slots)


def canonical_asked(asked) -> str:
    """Normalize a stats= string or stats dict to the canonical asked form."""
    if not asked:
        return ""
    if isinstance(asked, dict):
        return copy_asked(asked)
    d = {}
    for part in str(asked).split(","):
        part = part.strip()
        if not part or ":" not in part:
            continue
        k, _, v = part.partition(":")
        d[k.strip()] = v.strip()
    return copy_asked(d)


def rules_to_copy_stats(rules):
    """Alert rules -> stats dict. Keeps explicit 0 values (e.g. slots:0). Does not invent slots."""
    d = {}
    for k, v in (rules or {}).items():
        if isinstance(v, dict):
            val = v.get("min") if v.get("min") is not None else v.get("max")
        else:
            val = v
        if val is None:
            continue
        d[k] = val
    return d


def enforce_min_copy_sales(typical, sales, min_sales=MIN_COPY_SALES):
    """Never issue a typical price under min_sales of that exact copy.
    -> (typical_or_None, too_few_flag). A numeric typical with unknown sales is kept
    (the API itself returns null under 3); a numeric typical with sales < min is dropped."""
    typ = num_or_none(typical)
    n = num_or_none(sales)
    if n is not None and n < min_sales:
        return None, 1
    if typ is None:
        return None, 1 if n is None or n < min_sales else 0
    return typ, 0


def local_copy_median(prices, min_sales=MIN_COPY_SALES):
    """Median of exact-copy sale prices; (None, n) when n < min_sales. Never a fallback pool.

    Overflow prices are dropped first. Then values farther than 5x (or under 0.2x) the
    preliminary median are dropped as typo/outlier prices, and the median is recomputed.
    n is the count after those filters (the sales that actually formed the typical).
    """
    import statistics as _st
    ps = [p for p in prices if is_sane_price(p) and num_or_none(p) > 0]
    if len(ps) < min_sales:
        return None, len(ps)
    prelim = _st.median(ps)
    lo, hi = 0.2 * prelim, 5 * prelim
    trimmed = [p for p in ps if lo <= p <= hi]
    if len(trimmed) < min_sales:
        return None, len(trimmed)
    return _st.median(trimmed), len(trimmed)


def typical_from_sales(con, item_id, stats, since_ts=None, min_sales=MIN_COPY_SALES, world=None):
    """Local exact-copy typical from the sales table. Groups by copy_key (all shown
    stats + slots left), so clean and scrolled sales are never pooled. None if n < min_sales."""
    key = copy_key(stats)
    sql = "select unit_price, stats from sales_clean where item_id=? and unit_price>0"
    args = [item_id]
    if world:
        sql += " and world=?"
        args.append(world)
    if since_ts is not None:
        sql += " and sold_at>?"
        args.append(since_ts)
    ps = []
    for p, s in con.execute(sql, args):
        try:
            sd = json.loads(s) if s else {}
        except Exception:
            sd = {}
        if copy_key(sd) == key:
            ps.append(p)
    return local_copy_median(ps, min_sales)


SCHEMA = r"""
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS items (
  item_id INTEGER PRIMARY KEY, name TEXT,
  first_seen INTEGER, last_seen INTEGER, feed_listing_count INTEGER DEFAULT 0);

CREATE TABLE IF NOT EXISTS watchlist (
  item_id INTEGER PRIMARY KEY, name TEXT,
  source TEXT NOT NULL,            -- auto_feed_top | manual | flip_scout | ledger | historian ...
  priority INTEGER DEFAULT 50, active INTEGER DEFAULT 1,
  added_at INTEGER NOT NULL, added_by TEXT, notes TEXT);

-- one row per distinct listing (natural key); first/last seen updated on every sighting
CREATE TABLE IF NOT EXISTS listings (
  id INTEGER PRIMARY KEY,
  world TEXT NOT NULL DEFAULT 'windia',
  item_id INTEGER NOT NULL, name TEXT,
  shop_id TEXT NOT NULL, seq INTEGER,
  variant TEXT NOT NULL DEFAULT '',  -- sha1(stats) prefix; '' = no stats
  stats TEXT,                        -- JSON as returned
  slots INTEGER,                     -- stats.slots = remaining upgrade slots (when present)
  unit_price INTEGER, price INTEGER, per_bundle INTEGER, bundles INTEGER,
  quantity INTEGER,                  -- per_bundle * bundles
  channel INTEGER, room INTEGER, owner TEXT, title TEXT,
  x INTEGER, y INTEGER, area TEXT,
  listed_at INTEGER, seen_at INTEGER,     -- API timestamps
  first_seen INTEGER NOT NULL, last_seen INTEGER NOT NULL,  -- our observation times
  source TEXT                            -- feed | item_listings | feed_history
  -- 2026-12-03: no UNIQUE on the natural key any more. Identical items in one shop (same roll, price, listed_at)
  -- are separate rows. The API's own id is the feed `seq`: ux_listings_world_seq below. Rows without a seq (item
  -- listings endpoint has none) are matched by natural key + rank within the fetch (see upsert_listing).
  );
CREATE UNIQUE INDEX IF NOT EXISTS ux_listings_world_seq ON listings(world, seq) WHERE seq IS NOT NULL;
CREATE INDEX IF NOT EXISTS ix_listings_natkey ON listings(world, shop_id, item_id, variant, unit_price, per_bundle, listed_at);
CREATE INDEX IF NOT EXISTS ix_listings_item ON listings(item_id, last_seen);
CREATE INDEX IF NOT EXISTS ix_listings_seq ON listings(seq);
CREATE INDEX IF NOT EXISTS ix_listings_lastseen ON listings(last_seen);

CREATE TABLE IF NOT EXISTS item_listing_pulls (
  id INTEGER PRIMARY KEY, item_id INTEGER, pulled_at INTEGER, rows INTEGER, pages INTEGER, request_id INTEGER);

CREATE TABLE IF NOT EXISTS sales (
  id INTEGER PRIMARY KEY,
  world TEXT NOT NULL DEFAULT 'windia',
  item_id INTEGER NOT NULL,
  sold_at INTEGER NOT NULL, unit_price INTEGER, quantity INTEGER, quantity_raw INTEGER, time_to_sell INTEGER,
  channel INTEGER, room INTEGER, shop_id TEXT, owner TEXT, title TEXT,
  variant TEXT NOT NULL DEFAULT '', stats TEXT, slots INTEGER,
  fetched_at INTEGER NOT NULL,
  -- the sales API exposes no sale id. dup_idx = rank of this row among identical rows (same key) in the
  -- newest-first API response; identical sales are separate rows (2026-12-03). Old rows have dup_idx 0.
  dup_idx INTEGER NOT NULL DEFAULT 0,
  UNIQUE (world, item_id, sold_at, shop_id, unit_price, quantity, variant, dup_idx));
CREATE INDEX IF NOT EXISTS ix_sales_item_time ON sales(item_id, sold_at);

CREATE TABLE IF NOT EXISTS price_summaries (
  id INTEGER PRIMARY KEY,
  world TEXT NOT NULL DEFAULT 'windia',
  item_id INTEGER NOT NULL, name TEXT, days INTEGER NOT NULL, generated_at INTEGER NOT NULL,
  typical REAL, sales INTEGER, sales_30d INTEGER, listings INTEGER, stores INTEGER, channels INTEGER,
  cheapest_unit INTEGER, cheapest_channel INTEGER, cheapest_room INTEGER, cheapest_owner TEXT,
  cheapest_seen_at INTEGER, newest_seen_at INTEGER, maintenance INTEGER DEFAULT 0,
  fetched_at INTEGER NOT NULL,
  UNIQUE (world, item_id, days, generated_at));
CREATE INDEX IF NOT EXISTS ix_prices_item ON price_summaries(item_id, days, generated_at);
CREATE VIEW IF NOT EXISTS latest_prices AS
  SELECT p.* FROM price_summaries p
  JOIN (SELECT item_id, days, MAX(generated_at) g FROM price_summaries GROUP BY item_id, days) m
    ON p.item_id=m.item_id AND p.days=m.days AND p.generated_at=m.g;

CREATE TABLE IF NOT EXISTS smegas (
  id INTEGER PRIMARY KEY,           -- API id
  world TEXT NOT NULL DEFAULT 'windia',
  at INTEGER, ch INTEGER, kind TEXT, sender TEXT, text TEXT,
  item_id INTEGER, item_name TEXT, item TEXT, intent TEXT, price INTEGER, fetched_at INTEGER);
CREATE INDEX IF NOT EXISTS ix_smegas_at ON smegas(at);

CREATE TABLE IF NOT EXISTS api_calls (
  id INTEGER PRIMARY KEY, ts INTEGER NOT NULL, quota_day TEXT NOT NULL,
  endpoint TEXT NOT NULL, params TEXT, purpose TEXT,
  status INTEGER, market INTEGER NOT NULL, duration_ms INTEGER,
  minute_remaining INTEGER, daily_limit INTEGER, daily_remaining INTEGER,
  retry_after INTEGER, error TEXT, rows INTEGER);
CREATE INDEX IF NOT EXISTS ix_calls_ts ON api_calls(ts);
CREATE INDEX IF NOT EXISTS ix_calls_day ON api_calls(quota_day, purpose);

CREATE TABLE IF NOT EXISTS quota_daily (
  quota_day TEXT PRIMARY KEY,       -- UTC date; resets 00:00 UTC = 01:00 Europe/Berlin (CET)
  daily_limit INTEGER, server_remaining INTEGER, server_remaining_at INTEGER,
  our_market_calls INTEGER DEFAULT 0, our_other_calls INTEGER DEFAULT 0, refused_429 INTEGER DEFAULT 0,
  feed_calls INTEGER DEFAULT 0, prices_calls INTEGER DEFAULT 0, backfill_calls INTEGER DEFAULT 0,
  ondemand_calls INTEGER DEFAULT 0, historian_snap_calls INTEGER DEFAULT 0, reset_at INTEGER);

CREATE TABLE IF NOT EXISTS collector_status (
  id INTEGER PRIMARY KEY CHECK (id=1),
  pid INTEGER, started_at INTEGER, heartbeat_at INTEGER, state TEXT, detail TEXT,
  last_feed_poll_at INTEGER, last_feed_new INTEGER, latest_seq INTEGER,
  last_prices_at INTEGER, last_historian_snap_at INTEGER, feed_interval_s INTEGER, version INTEGER,
  feed_catchup_before TEXT, feed_catchup_since INTEGER, feed_catchup_newest INTEGER,
  feed_catchup_skip_id INTEGER);

CREATE TABLE IF NOT EXISTS flags (
  name TEXT PRIMARY KEY,            -- stale_feed | maintenance | api_errors | auth | quota_low | no_token | feed_gap
  active INTEGER NOT NULL, since INTEGER, updated_at INTEGER, cleared_at INTEGER, detail TEXT);
CREATE TABLE IF NOT EXISTS flag_events (
  id INTEGER PRIMARY KEY, ts INTEGER, name TEXT, active INTEGER, detail TEXT);

CREATE TABLE IF NOT EXISTS backfill_progress (
  job TEXT NOT NULL,                -- sales | feed_history
  item_id INTEGER NOT NULL DEFAULT 0,
  days INTEGER, cursor TEXT, pages INTEGER DEFAULT 0, rows INTEGER DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'pending',  -- pending | running | done | error
  started_at INTEGER, updated_at INTEGER, done_at INTEGER, oldest_ts INTEGER, newest_ts INTEGER, error TEXT,
  PRIMARY KEY (job, item_id));

-- on-demand pull queue: CLI inserts, daemon executes (single process owns the rate limiter)
CREATE TABLE IF NOT EXISTS requests (
  id INTEGER PRIMARY KEY, kind TEXT NOT NULL,   -- sales | listings | prices | smegas | credits
  item_id INTEGER, params TEXT, requested_by TEXT, priority INTEGER DEFAULT 10,
  status TEXT NOT NULL DEFAULT 'queued',        -- queued | running | done | error
  created_at INTEGER, started_at INTEGER, done_at INTEGER, calls INTEGER DEFAULT 0, rows INTEGER DEFAULT 0, result TEXT,
  available_at INTEGER, attempts INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_requests_status ON requests(status, priority, id);

-- resumable on-demand / backfill sales cursor per item + day window
CREATE TABLE IF NOT EXISTS sales_pull_cursor (
  item_id INTEGER NOT NULL, days INTEGER NOT NULL,
  next_before TEXT, pages INTEGER DEFAULT 0, rows INTEGER DEFAULT 0,
  oldest_ts INTEGER, newest_ts INTEGER, updated_at INTEGER, last_request_id INTEGER,
  PRIMARY KEY (item_id, days));

-- listing-feed windows that hit the page cap after latest_seq was advanced (permanently skipped unless recovered)
CREATE TABLE IF NOT EXISTS feed_skips (
  id INTEGER PRIMARY KEY,
  ts INTEGER NOT NULL,
  since_seq INTEGER NOT NULL,
  newest_seq INTEGER NOT NULL,
  before_seq INTEGER,          -- oldest seq we did store; resume with since=since_seq&before=before_seq
  pages INTEGER, new_rows INTEGER,
  recovered_at INTEGER, recovered_rows INTEGER, detail TEXT);

-- Historian hourly listing snapshots (time-to-sell trial). Independent of listings.last_seen.
CREATE TABLE IF NOT EXISTS historian_listing_passes (
  id INTEGER PRIMARY KEY,
  pass_no INTEGER NOT NULL,
  source TEXT NOT NULL,             -- hourly | queued_oneoff
  started_at INTEGER NOT NULL,
  finished_at INTEGER,
  quota_day TEXT,
  rank_day TEXT,                    -- Europe/Berlin date of the roster
  n_scrolls INTEGER,
  n_nx INTEGER,
  n_items INTEGER,
  n_listings INTEGER DEFAULT 0,
  n_new INTEGER DEFAULT 0,
  n_disappeared INTEGER DEFAULT 0,
  calls INTEGER DEFAULT 0,
  pages INTEGER DEFAULT 0,
  thinned INTEGER DEFAULT 0,        -- 0 full top-N, 1 thinned, 2 skipped
  skip_reason TEXT,
  status TEXT);
CREATE INDEX IF NOT EXISTS ix_hpass_no ON historian_listing_passes(pass_no, source);

CREATE TABLE IF NOT EXISTS historian_listing_snapshots (
  id INTEGER PRIMARY KEY,
  pass_id INTEGER NOT NULL,
  pass_seen_at INTEGER NOT NULL,    -- when this pass observed the listing
  item_id INTEGER NOT NULL,
  name TEXT,
  shop_id TEXT NOT NULL,
  seq INTEGER,
  variant TEXT NOT NULL DEFAULT '',
  unit_price INTEGER,
  per_bundle INTEGER,
  listed_at INTEGER,
  price INTEGER,
  bundles INTEGER,
  quantity INTEGER,
  channel INTEGER, room INTEGER, owner TEXT, title TEXT,
  api_seen_at INTEGER,              -- API seen_at
  UNIQUE (pass_id, shop_id, item_id, variant, unit_price, per_bundle, listed_at));
CREATE INDEX IF NOT EXISTS ix_hsnap_item ON historian_listing_snapshots(item_id, pass_seen_at);
CREATE INDEX IF NOT EXISTS ix_hsnap_pass ON historian_listing_snapshots(pass_id, item_id);

CREATE TABLE IF NOT EXISTS historian_listing_presence (
  world TEXT NOT NULL DEFAULT 'windia',
  item_id INTEGER NOT NULL,
  shop_id TEXT NOT NULL,
  variant TEXT NOT NULL DEFAULT '',
  unit_price INTEGER,
  per_bundle INTEGER,
  listed_at INTEGER,
  first_pass_id INTEGER NOT NULL,
  last_pass_id INTEGER NOT NULL,
  first_seen_at INTEGER NOT NULL,
  last_seen_at INTEGER NOT NULL,
  disappeared_at INTEGER,           -- pass_seen_at of the first later pass that missed it
  PRIMARY KEY (world, shop_id, item_id, variant, unit_price, per_bundle, listed_at));
CREATE INDEX IF NOT EXISTS ix_hpres_item ON historian_listing_presence(item_id, disappeared_at);

CREATE TABLE IF NOT EXISTS historian_listing_roster (
  rank_day TEXT NOT NULL,
  grp TEXT NOT NULL,                -- scrolls | nx
  rank INTEGER NOT NULL,
  item_id INTEGER NOT NULL,
  name TEXT,
  sales_7d INTEGER,
  ranked_at INTEGER NOT NULL,
  PRIMARY KEY (rank_day, grp, rank));
CREATE INDEX IF NOT EXISTS ix_hroster_item ON historian_listing_roster(item_id, rank_day);

CREATE TABLE IF NOT EXISTS historian_listing_rank_log (
  id INTEGER PRIMARY KEY,
  ts INTEGER NOT NULL,
  rank_day TEXT NOT NULL,
  prev_day TEXT,
  grp TEXT NOT NULL,
  item_id INTEGER NOT NULL,
  name TEXT,
  change TEXT NOT NULL,             -- added | removed | rank_change
  rank INTEGER,
  prev_rank INTEGER,
  sales_7d INTEGER);

CREATE VIEW IF NOT EXISTS historian_time_to_sell AS
  SELECT item_id, shop_id, variant, unit_price, per_bundle, listed_at,
         first_pass_id, last_pass_id, first_seen_at, last_seen_at, disappeared_at,
         (disappeared_at - listed_at) AS time_to_sell_listed,
         (disappeared_at - first_seen_at) AS time_to_sell_observed
  FROM historian_listing_presence
  WHERE disappeared_at IS NOT NULL;

-- AM-31: overflow prices filtered. Same-shop same-second same-price bursts of
-- more than 5 rows collapse to one row (the API often emits one row per unit).
-- Raw sales/listings tables are unchanged. Outlier typo prices among a copy
-- are dropped in local_copy_median, not in this view.
CREATE VIEW IF NOT EXISTS sales_clean AS
  SELECT id, world, item_id, sold_at, unit_price, quantity, time_to_sell, channel, room,
         shop_id, owner, title, variant, stats, slots, fetched_at, quantity_raw, dup_idx, slots_unknown
  FROM (
    SELECT s.*,
           COUNT(*) OVER (
             PARTITION BY world, item_id, IFNULL(shop_id,''), sold_at, unit_price, quantity, IFNULL(variant,'')
           ) AS _bn,
           ROW_NUMBER() OVER (
             PARTITION BY world, item_id, IFNULL(shop_id,''), sold_at, unit_price, quantity, IFNULL(variant,'')
             ORDER BY id
           ) AS _bi
    FROM sales s
    WHERE unit_price BETWEEN 0 AND 2147483647
  )
  WHERE _bn <= 5 OR _bi = 1;
CREATE VIEW IF NOT EXISTS listings_clean AS
  SELECT * FROM listings
  WHERE unit_price BETWEEN 0 AND 2147483647
    AND price BETWEEN 0 AND 2147483647;
"""


def connect(path=DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    con = sqlite3.connect(path, timeout=30, isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=30000")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("PRAGMA foreign_keys=ON")
    return con


def init_db(con):
    con.executescript(SCHEMA)
    con.execute("INSERT OR IGNORE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
    con.execute("INSERT OR IGNORE INTO meta VALUES('world', 'windia')")
    con.execute("INSERT OR IGNORE INTO meta VALUES('created_at', ?)", (str(now()),))
    for k, v in DEFAULTS.items():
        con.execute("INSERT OR IGNORE INTO config VALUES(?,?)", (k, str(v)))
    con.execute("INSERT OR IGNORE INTO collector_status(id, state, version) VALUES(1,'never_started',?)", (SCHEMA_VERSION,))
    migrate(con)


def _has_col(con, table, col):
    return any(r[1] == col for r in con.execute(f"PRAGMA table_info({table})"))


def migrate(con):
    """Idempotent schema/config upgrades. Never drops data."""
    for table, col, decl in (
        ("items", "category", "TEXT"),
        ("items", "subcategory", "TEXT"),
        ("items", "bucket", "TEXT"),
        ("items", "is_nx", "INTEGER"),
        ("items", "median_unit", "INTEGER"),
        ("watchlist", "category", "TEXT"),
    ):
        if not _has_col(con, table, col):
            con.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
    con.executescript("""
    CREATE VIEW IF NOT EXISTS api_usage AS
      SELECT d.quota_day,
             d.daily_limit,
             d.server_remaining,
             d.server_remaining_at,
             d.our_market_calls,
             d.our_other_calls,
             d.refused_429,
             d.feed_calls,
             d.prices_calls,
             d.backfill_calls,
             d.ondemand_calls,
             d.reset_at,
             (SELECT COUNT(*) FROM api_calls c WHERE c.quota_day=d.quota_day) AS calls_logged,
             (SELECT MAX(ts) FROM api_calls c WHERE c.quota_day=d.quota_day) AS last_call_at,
             (SELECT MIN(daily_limit) FROM api_calls c WHERE c.quota_day=d.quota_day AND daily_limit IS NOT NULL) AS header_limit_min,
             (SELECT MAX(daily_limit) FROM api_calls c WHERE c.quota_day=d.quota_day AND daily_limit IS NOT NULL) AS header_limit_max
      FROM quota_daily d;
    """)
    # Retune config keys to the new team/add-on defaults (safe: these are budget knobs, not data).
    # Only bump keys we own; do not clobber a human-set value recorded after this migrate stamp.
    if kv_get(con, "config_retune", "") == "":   # fresh DB only; later stamps are set by the versioned blocks below (never re-run on every start)
        for k, v in DEFAULTS.items():
            con.execute("INSERT INTO config VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, str(v)))
        kv_set(con, "config_retune", "2026-11-25-addon3000")
    # v3: catch-up state, request delay, sales cursors, feed skip log
    for table, col, decl in (
        ("collector_status", "feed_catchup_before", "TEXT"),
        ("collector_status", "feed_catchup_since", "INTEGER"),
        ("collector_status", "feed_catchup_newest", "INTEGER"),
        ("collector_status", "feed_catchup_skip_id", "INTEGER"),
        ("requests", "available_at", "INTEGER"),
        ("requests", "attempts", "INTEGER DEFAULT 0"),
    ):
        if not _has_col(con, table, col):
            con.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS recurring_jobs (
      grp TEXT NOT NULL,                -- aramo_listed | aramo_sold | alert_item
      item_id INTEGER NOT NULL,
      name TEXT, do_listings INTEGER DEFAULT 0, do_sales INTEGER DEFAULT 1,
      est_calls_day REAL, value_hint INTEGER,
      status TEXT NOT NULL DEFAULT 'active',   -- active | dropped | stale
      drop_reason TEXT, updated_at INTEGER, last_run_at INTEGER, last_ok_at INTEGER,
      runs INTEGER DEFAULT 0, last_calls INTEGER, last_new_sales INTEGER, last_listings INTEGER, last_error TEXT,
      PRIMARY KEY (grp, item_id));
    CREATE VIEW IF NOT EXISTS seller_sales AS
      SELECT owner, shop_id, channel, room, title, item_id, sold_at, unit_price, quantity, time_to_sell, slots, stats FROM sales;
    CREATE VIEW IF NOT EXISTS shop_state AS
      SELECT owner, shop_id, channel, room, MAX(title) title, COUNT(*) listing_rows,
             MIN(listed_at) first_listed_at, MAX(seen_at) api_seen_at, MAX(last_seen) our_last_seen
      FROM listings GROUP BY shop_id;
    CREATE TABLE IF NOT EXISTS sales_pull_cursor (
      item_id INTEGER NOT NULL, days INTEGER NOT NULL,
      next_before TEXT, pages INTEGER DEFAULT 0, rows INTEGER DEFAULT 0,
      oldest_ts INTEGER, newest_ts INTEGER, updated_at INTEGER, last_request_id INTEGER,
      PRIMARY KEY (item_id, days));
    CREATE TABLE IF NOT EXISTS feed_skips (
      id INTEGER PRIMARY KEY,
      ts INTEGER NOT NULL,
      since_seq INTEGER NOT NULL,
      newest_seq INTEGER NOT NULL,
      before_seq INTEGER,
      pages INTEGER, new_rows INTEGER,
      recovered_at INTEGER, recovered_rows INTEGER, detail TEXT);
    """)
    if kv_get(con, "feed_skips_seeded", "") != "2026-11-26-burst":
        # Windows where a poll hit the page cap and latest_seq was advanced, skipping older pages.
        # before_seq = oldest listing seq we actually stored in (since_seq, newest_seq].
        for row in (
            (1795647427, 3970430, 3971965, 3970672, 8, 940, "2026-11-25 23:57:07 CET cap=8"),
            (1795648794, 3978766, 3982843, 3980736, 12, 1446, "2026-11-26 00:19:54 CET cap=12 post-patch burst"),
            (1795650252, 3982843, 3994553, 3992694, 12, 1465, "2026-11-26 00:44:12 CET cap=12"),
            (1795650919, 3995806, 4000468, 3998332, 12, 1436, "2026-11-26 00:55:19 CET cap=12"),
        ):
            ts, since_s, newest, before_s, pages, new_rows, detail = row
            exists = con.execute(
                "SELECT 1 FROM feed_skips WHERE since_seq=? AND newest_seq=?", (since_s, newest)
            ).fetchone()
            if not exists:
                con.execute(
                    """INSERT INTO feed_skips(ts,since_seq,newest_seq,before_seq,pages,new_rows,detail)
                       VALUES(?,?,?,?,?,?,?)""",
                    (ts, since_s, newest, before_s, pages, new_rows, detail),
                )
        kv_set(con, "feed_skips_seeded", "2026-11-26-burst")

    if not _has_col(con, "recurring_jobs", "interval_s"):
        con.execute("ALTER TABLE recurring_jobs ADD COLUMN interval_s INTEGER")
    # v4: raw API sales quantity (nullable); keep quantity as the 0->1 compatibility value
    if not _has_col(con, "sales", "quantity_raw"):
        con.execute("ALTER TABLE sales ADD COLUMN quantity_raw INTEGER")
    con.execute("DROP VIEW IF EXISTS seller_sales")
    con.execute("""CREATE VIEW seller_sales AS
      SELECT owner, shop_id, channel, room, title, item_id, sold_at, unit_price, quantity, quantity_raw,
             time_to_sell, slots, stats FROM sales""")
    if kv_get(con, "config_retune", "") != "2026-11-26-18k":
        for k, v in (
            ("daily_limit_fallback", 18000),
            ("reserve_calls", 1500),
            ("feed_hard_stop_calls", 50),
            ("feed_min_interval_s", 600),
            ("feed_min_pages", 2),
            ("feed_daily_cap", 8640),
            ("feed_max_pages_per_poll", 27),
            ("recurring_daily_cap", 3375),
            ("watchdog_stale_feed_s", 1800),
        ):
            con.execute("INSERT INTO config VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                        (k, str(v)))
        kv_set(con, "config_retune", "2026-11-26-18k")
    # v5: historian hourly listing-snapshot trial (own cap, not under recurring_daily_cap)
    for k in (
        "historian_snap_interval_s", "historian_snap_daily_cap", "historian_snap_max_pages",
        "historian_snap_top_n", "historian_snap_thin_n", "historian_snap_thin_remaining",
        "historian_snap_skip_remaining", "historian_snap_until_ts", "historian_snap_until",
    ):
        if k in DEFAULTS:
            con.execute("INSERT OR IGNORE INTO config VALUES(?,?)", (k, str(DEFAULTS[k])))
    if not _has_col(con, "quota_daily", "historian_snap_calls"):
        con.execute("ALTER TABLE quota_daily ADD COLUMN historian_snap_calls INTEGER DEFAULT 0")
    if not _has_col(con, "collector_status", "last_historian_snap_at"):
        con.execute("ALTER TABLE collector_status ADD COLUMN last_historian_snap_at INTEGER")
    con.execute("DROP VIEW IF EXISTS api_usage")
    con.execute("""
    CREATE VIEW api_usage AS
      SELECT d.quota_day,
             d.daily_limit,
             d.server_remaining,
             d.server_remaining_at,
             d.our_market_calls,
             d.our_other_calls,
             d.refused_429,
             d.feed_calls,
             d.prices_calls,
             d.backfill_calls,
             d.ondemand_calls,
             d.historian_snap_calls,
             d.reset_at,
             (SELECT COUNT(*) FROM api_calls c WHERE c.quota_day=d.quota_day) AS calls_logged,
             (SELECT MAX(ts) FROM api_calls c WHERE c.quota_day=d.quota_day) AS last_call_at,
             (SELECT MIN(daily_limit) FROM api_calls c WHERE c.quota_day=d.quota_day AND daily_limit IS NOT NULL) AS header_limit_min,
             (SELECT MAX(daily_limit) FROM api_calls c WHERE c.quota_day=d.quota_day AND daily_limit IS NOT NULL) AS header_limit_max
      FROM quota_daily d
    """)
    # API-DOCS-1206: '? slots' flag, typical flag / roll range, exact-copy prices (/v1/prices?stats=)
    for table, col, decl in (
        ("sales", "slots_unknown", "INTEGER DEFAULT 0"),
        ("listings", "slots_unknown", "INTEGER DEFAULT 0"),
        ("price_summaries", "typical_flag", "TEXT"),
        ("price_summaries", "roll_min", "REAL"),
        ("price_summaries", "roll_max", "REAL"),
    ):
        if not _has_col(con, table, col):
            con.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
    con.execute("""CREATE TABLE IF NOT EXISTS price_copy (
      id INTEGER PRIMARY KEY, world TEXT NOT NULL DEFAULT 'windia', item_id INTEGER NOT NULL, name TEXT,
      asked TEXT NOT NULL,            -- stats= string we sent, e.g. 'slots:7,wdef:42'
      stats TEXT, stats_key TEXT,     -- copy.stats as the API read it
      typical INTEGER,                -- NULL when copy.typical is null / not a number (under 3 sales): NO price, never 0
      sales INTEGER,                  -- copy.sales (NULL = could not be read)
      too_few INTEGER NOT NULL DEFAULT 0, typical_flag TEXT, slots_unknown INTEGER NOT NULL DEFAULT 0,
      roll_min REAL, roll_max REAL, days INTEGER, generated_at INTEGER, fetched_at INTEGER NOT NULL,
      UNIQUE (item_id, asked, generated_at))""")
    con.execute("CREATE INDEX IF NOT EXISTS ix_price_copy_item ON price_copy(item_id, asked, fetched_at)")
    # Re-run SCHEMA's CREATE IF NOT EXISTS for new snapshot tables/views on existing DBs.
    con.executescript(SCHEMA)
    # AM-31: CREATE VIEW IF NOT EXISTS would keep a stale sales_clean; always replace.
    con.execute("DROP VIEW IF EXISTS sales_clean")
    con.execute("DROP VIEW IF EXISTS listings_clean")
    con.executescript(SCHEMA)
    kv_set(con, "schema_version", SCHEMA_VERSION)


def sales_pull_ages(con, since_days=4, ts=None):
    """{item_id: last successful /v1/items/<id>/sales call ts} from api_calls (any purpose)."""
    t = ts or time.time()
    out = {}
    for r in con.execute("""SELECT endpoint, MAX(ts) t FROM api_calls
                            WHERE ts>? AND status=200 AND endpoint LIKE '/v1/items/%/sales' GROUP BY endpoint""",
                         (int(t - since_days * 86400),)):
        try:
            out[int(r["endpoint"].split("/")[3])] = r["t"]
        except (IndexError, ValueError):
            pass
    return out


def tape_freshness(con, ts=None):
    """Freshness of the sales tape: watchlist items (and all stored items) by last sales pull and newest sale."""
    t = ts or time.time()
    pulls = sales_pull_ages(con, ts=t)
    wl = [r[0] for r in con.execute("SELECT item_id FROM watchlist WHERE active=1")]
    newest = {r[0]: (r[1], r[2]) for r in con.execute("SELECT item_id, MAX(sold_at), MIN(sold_at) FROM sales GROUP BY item_id")
              if r[1] is not None and r[2] is not None}
    stale_s = int(cfg(con, "stale_sales_s"))
    # never-pulled items have age None: sort them last without comparing None to numbers (fix 2026-12-01)
    ages = sorted((((t - pulls[i]) if i in pulls else None, i) for i in wl), key=lambda x: (x[0] is None, x[0] or 0, x[1]))
    never = [i for a, i in ages if a is None]
    known = [(a, i) for a, i in ages if a is not None]
    over = [i for a, i in known if a > stale_s] + never
    oldest = max(known)[0] if known else None
    cov24 = sum(1 for i in wl if i in pulls and (t - pulls[i]) <= stale_s
                and newest.get(i) and newest[i][1] <= t - 86400)
    tape_all = [i for i in newest if newest[i][0] > t - cfg(con, "tape_max_age_days") * 86400]
    tape_non = [i for i in tape_all if i not in set(wl)]
    tape_fresh = sum(1 for i in tape_non if i in pulls and (t - pulls[i]) <= 6 * 3600)
    wl_newest_age = sorted((t - newest[i][0]) for i in wl if i in newest)
    return {"watchlist_n": len(wl), "oldest_pull_age_s": oldest, "never_pulled_4d": len(never),
            "over_stale_limit": len(over), "stale_limit_s": stale_s,
            "stale_item_ids": over[:20], "coverage_24h_ok": cov24,
            "wl_median_newest_sale_age_s": wl_newest_age[len(wl_newest_age) // 2] if wl_newest_age else None,
            "tape_nonwl_n": len(tape_non), "tape_nonwl_pulled_6h": tape_fresh}


def purpose_budgets(con, n_watch=None):
    """Per-purpose daily budgets derived from the *server* daily limit (not a hardcoded 5000)."""
    q = quota_state(con)
    limit = q["limit"]
    reserve = cfg(con, "lean_reserve_calls") if lean_active(con) else cfg(con, "reserve_calls")
    if n_watch is None:
        n_watch = con.execute("SELECT COUNT(*) FROM watchlist WHERE active=1").fetchone()[0]
    windows = len(str(cfg(con, "prices_days")).split(","))
    prices_day = max(1, -(-n_watch // 60)) * windows * max(1, int(86400 / max(cfg(con, "prices_interval_s"), 1)))
    wanted_feed = cfg(con, "feed_daily_cap")
    feed_cap = min(wanted_feed, max(0, limit - reserve - prices_day))
    snap_until = 0
    try:
        snap_until = int(cfg(con, "historian_snap_until_ts"))
    except (TypeError, ValueError, KeyError):
        snap_until = 0
    snap_cap = int(cfg(con, "historian_snap_daily_cap") or 0) if (snap_until and now() < snap_until) else 0
    leftover = max(0, limit - reserve - feed_cap - prices_day - snap_cap)
    cap = cfg(con, "backfill_daily_cap")
    backfill_cap = leftover if cap == 0 else min(cap, leftover)
    return {"limit": limit, "reserve": reserve, "feed_cap": feed_cap, "prices_day": prices_day,
            "backfill_cap": backfill_cap, "n_watch": n_watch, "q": q, "historian_snap_cap": snap_cap}


def cfg(con, key):
    r = con.execute("SELECT value FROM config WHERE key=?", (key,)).fetchone()
    v = r[0] if r else DEFAULTS[key]
    try:
        return int(v)
    except (TypeError, ValueError):
        return v


def kv_get(con, key, default=None):
    r = con.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    return r[0] if r else default


def kv_set(con, key, value):
    con.execute("INSERT INTO meta VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))


def set_flag(con, name, active, detail=None):
    t = now()
    r = con.execute("SELECT active FROM flags WHERE name=?", (name,)).fetchone()
    was = r[0] if r else None
    if active:
        con.execute("""INSERT INTO flags(name,active,since,updated_at,detail) VALUES(?,1,?,?,?)
            ON CONFLICT(name) DO UPDATE SET active=1, updated_at=excluded.updated_at, detail=excluded.detail,
            since=CASE WHEN flags.active=1 THEN flags.since ELSE excluded.since END, cleared_at=NULL""",
                    (name, t, t, detail))
    elif was:
        con.execute("UPDATE flags SET active=0, cleared_at=?, updated_at=? WHERE name=?", (t, t, name))
    if bool(was) != bool(active) and not (was is None and not active):
        con.execute("INSERT INTO flag_events(ts,name,active,detail) VALUES(?,?,?,?)", (t, name, int(bool(active)), detail))




def sales_cursor_get(con, item_id, days):
    r = con.execute("SELECT * FROM sales_pull_cursor WHERE item_id=? AND days=?", (item_id, int(days))).fetchone()
    return dict(r) if r else None


def sales_cursor_save(con, item_id, days, next_before, pages=0, rows=0, oldest_ts=None, newest_ts=None, request_id=None):
    """Store the oldest (furthest-back) sales `before` cursor for this item/window. Clear when complete."""
    if not next_before:
        con.execute("DELETE FROM sales_pull_cursor WHERE item_id=? AND days=?", (item_id, int(days)))
        return
    con.execute("""INSERT INTO sales_pull_cursor(item_id,days,next_before,pages,rows,oldest_ts,newest_ts,updated_at,last_request_id)
                   VALUES(?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(item_id,days) DO UPDATE SET
                     next_before=excluded.next_before, pages=excluded.pages, rows=excluded.rows,
                     oldest_ts=CASE WHEN excluded.oldest_ts IS NULL THEN sales_pull_cursor.oldest_ts
                                    WHEN sales_pull_cursor.oldest_ts IS NULL THEN excluded.oldest_ts
                                    ELSE MIN(sales_pull_cursor.oldest_ts, excluded.oldest_ts) END,
                     newest_ts=CASE WHEN excluded.newest_ts IS NULL THEN sales_pull_cursor.newest_ts
                                    WHEN sales_pull_cursor.newest_ts IS NULL THEN excluded.newest_ts
                                    ELSE MAX(sales_pull_cursor.newest_ts, excluded.newest_ts) END,
                     updated_at=excluded.updated_at, last_request_id=excluded.last_request_id""",
                (item_id, int(days), str(next_before), pages, rows, oldest_ts, newest_ts, now(), request_id))


# ---------------------------------------------------------------- API client
class ApiError(Exception):
    def __init__(self, status, body, retry_after=None):
        super().__init__(f"HTTP {status}: {str(body)[:200]}")
        self.status, self.body, self.retry_after = status, body, retry_after


class Client:
    """Single-process client: sliding-window per-minute limiter + quota bookkeeping in db."""

    def __init__(self, con, log=print):
        self.con, self.log = con, log
        tok = ensure_mesos_token()
        if not tok:
            raise RuntimeError("MESOS_WATCH_TOKEN not set")
        self._auth = "Bearer " + tok   # kept private; never logged
        del tok
        self.window = []               # timestamps of our calls in last 60 s
        self.blocked_until = 0.0       # from Retry-After / X-RateLimit-Reset
        self.daily_blocked_until = 0.0

    def __repr__(self):
        return "<Client token=***>"

    def _pace(self):
        cap = cfg(self.con, "minute_cap")
        while True:
            t = time.time()
            self.window = [x for x in self.window if t - x < 60]
            wait = max(0.0, self.blocked_until - t)
            if len(self.window) >= cap:
                wait = max(wait, 60 - (t - self.window[0]) + 0.05)
            if wait <= 0:
                return
            time.sleep(min(wait, 60))

    def get(self, path, params=None, purpose="misc", market=True):
        if not path.startswith(ALLOWED_ENDPOINT_PREFIXES) or path.startswith("/v1/alerts"):
            raise ValueError("endpoint not allowed for collector: " + path)
        params = dict(params or {})
        if market and path != "/v1/credits":
            params["world"] = WORLD   # always force WINDIA
        if market and time.time() < self.daily_blocked_until:
            raise ApiError(429, "daily quota exhausted (local)", int(self.daily_blocked_until - time.time()))
        self._pace()
        url = BASE_URL + path + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(url, headers={"Authorization": self._auth, "Accept": "application/json",
                                                   "User-Agent": "windia-market-collector/1"})
        t0 = time.time()
        self.window.append(t0)
        status, body, hdrs, err = None, None, {}, None
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                status, hdrs, raw = r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            status, hdrs, raw = e.code, dict(e.headers or {}), e.read()
        except Exception as e:  # network
            status, raw, err = 0, b"", type(e).__name__ + ": " + str(e)[:200]
        dur = int((time.time() - t0) * 1000)
        h = {k.lower(): v for k, v in hdrs.items()}
        def hi(k):
            try:
                return int(h[k])
            except (KeyError, ValueError, TypeError):
                return None
        try:
            body = json.loads(raw) if raw else None
        except ValueError:
            body = {"raw": raw[:200].decode("utf-8", "replace")}
        retry_after = hi("retry-after")
        mrem, mreset = hi("x-ratelimit-remaining"), hi("x-ratelimit-reset")
        dlim, drem, dreset = hi("x-ratelimit-daily-limit"), hi("x-ratelimit-daily-remaining"), hi("x-ratelimit-daily-reset")
        # API-DOCS-1206: pace on the documented headers: at <=2 calls left in the window wait X-RateLimit-Reset (+0.5 s)
        if mrem is not None and mrem <= 2 and mreset is not None:
            self.blocked_until = max(self.blocked_until, time.time() + mreset + 0.5)
        if status == 429:
            ra = retry_after or 60
            if drem == 0 or ra > 120:
                self.daily_blocked_until = time.time() + ra
            else:
                self.blocked_until = max(self.blocked_until, time.time() + ra)
        if status and status >= 400 and not err:
            err = (body or {}).get("error") if isinstance(body, dict) else str(body)[:100]
        safe_params = json.dumps({k: v for k, v in params.items()}, sort_keys=True)
        counted = 1 if (market and status and status != 429 and not (status == 403 and isinstance(body, dict) and body.get("error") == "zenith_locked")) else 0
        day = quota_day(t0)
        c = self.con
        c.execute("""INSERT INTO api_calls(ts,quota_day,endpoint,params,purpose,status,market,duration_ms,
                  minute_remaining,daily_limit,daily_remaining,retry_after,error) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (int(t0), day, path, safe_params, purpose, status, counted, dur, mrem, dlim, drem, retry_after, err))
        c.execute("INSERT OR IGNORE INTO quota_daily(quota_day, reset_at) VALUES(?,?)", (day, next_reset_ts(t0)))
        col = {"feed": "feed_calls", "prices": "prices_calls", "backfill": "backfill_calls", "ondemand": "ondemand_calls", "historian_snap": "historian_snap_calls"}.get(purpose.split(":")[0])
        sets = ["our_market_calls=our_market_calls+?", "our_other_calls=our_other_calls+?", "refused_429=refused_429+?"]
        vals = [counted, 0 if market else 1, 1 if status == 429 else 0]
        if col and counted:
            sets.append(f"{col}={col}+1")
        if drem is not None:
            sets += ["server_remaining=?", "server_remaining_at=?"]
            vals += [drem, int(t0)]
        if dlim is not None:
            sets.append("daily_limit=?"); vals.append(dlim)
        c.execute(f"UPDATE quota_daily SET {', '.join(sets)} WHERE quota_day=?", (*vals, day))
        self.last_call_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        if status == 200:
            self._capture_shape(path, body)
            return body
        raise ApiError(status, body if body is not None else err, retry_after)

    def _capture_shape(self, path, body):
        """Record top-level and row keys once per endpoint family (no payloads, no token)."""
        if path.startswith("/v1/items/") and path.endswith("/sales"):
            key = "api_shape:/v1/items/<id>/sales"
        elif path.startswith("/v1/items/") and path.endswith("/listings"):
            key = "api_shape:/v1/items/<id>/listings"
        else:
            key = "api_shape:" + path
        if kv_get(self.con, key):
            return
        shape = {"path": path, "top": sorted(body.keys()) if isinstance(body, dict) else type(body).__name__}
        if isinstance(body, dict):
            for k, v in body.items():
                if isinstance(v, list) and v and isinstance(v[0], dict):
                    shape["row_key"] = k
                    shape["row"] = sorted(v[0].keys())
                    break
                if isinstance(v, dict) and k in ("items",):
                    # /v1/prices items is a list; handled above. cheapest_where etc.
                    pass
        kv_set(self.con, key, json.dumps(shape))

    def note_rows(self, n):
        self.con.execute("UPDATE api_calls SET rows=? WHERE id=?", (n, self.last_call_id))


# ---------------------------------------------------------------- quota view
def quota_state(con):
    day = quota_day()
    r = con.execute("SELECT * FROM quota_daily WHERE quota_day=?", (day,)).fetchone()
    limit = (r["daily_limit"] if r and r["daily_limit"] else None) or cfg(con, "daily_limit_fallback")
    ours = r["our_market_calls"] if r else 0
    srv = r["server_remaining"] if r and r["server_remaining"] is not None else None
    remaining = srv if srv is not None else limit - ours
    return {"day": day, "limit": limit, "our_used": ours, "server_remaining": srv,
            "server_remaining_at": r["server_remaining_at"] if r else None,
            "remaining": remaining, "used_account": limit - remaining,
            "reset_at": next_reset_ts(), "row": dict(r) if r else {}}


# ---------------------------------------------------------------- upserts
def _touch_item(con, item_id, name, ts, feed=False):
    con.execute("""INSERT INTO items(item_id,name,first_seen,last_seen,feed_listing_count) VALUES(?,?,?,?,?)
        ON CONFLICT(item_id) DO UPDATE SET name=COALESCE(excluded.name, items.name),
        last_seen=MAX(items.last_seen, excluded.last_seen),
        feed_listing_count=items.feed_listing_count+excluded.feed_listing_count""",
                (item_id, name, ts, ts, 1 if feed else 0))


def _upsert_listing_legacy(con, L, item_id=None, source="feed"):
    """Insert or refresh one listing. Returns True if it was new."""
    t = now()
    item_id = L.get("item_id", item_id)
    stats = L.get("stats")
    slots, slots_unk = slots_of(stats)
    per_bundle, bundles = L.get("per_bundle"), L.get("bundles")
    qty = per_bundle * bundles if isinstance(per_bundle, int) and isinstance(bundles, int) else None
    area = json.dumps(L["area"]) if L.get("area") is not None else None
    # NULLs are coerced so the UNIQUE natural key always dedupes
    key = (WORLD, L.get("shop_id") or "", item_id, stats_key(stats), L.get("unit_price") if L.get("unit_price") is not None else -1,
           per_bundle if per_bundle is not None else 1, L.get("listed_at") or 0)
    cur = con.execute("""INSERT OR IGNORE INTO listings(world,shop_id,item_id,variant,unit_price,per_bundle,listed_at,
          name,seq,stats,slots,price,bundles,quantity,channel,room,owner,title,x,y,area,seen_at,first_seen,last_seen,source)
          VALUES(?,?,?,?,?,?,?, ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (*key, L.get("name"), L.get("seq"), json.dumps(stats, sort_keys=True) if stats is not None else None,
                       slots, L.get("price"), bundles, qty, L.get("channel"), L.get("room"), L.get("owner"), L.get("title"),
                       L.get("x"), L.get("y"), area, L.get("seen_at"), t, t, source))
    fresh = cur.rowcount == 1
    _flag_new_overflow("listings", L.get("unit_price"), L.get("price"), fresh=fresh)
    if fresh and slots_unk:
        con.execute("UPDATE listings SET slots_unknown=1 WHERE id=last_insert_rowid()")
    if not fresh:
        con.execute("""UPDATE listings SET seq=COALESCE(seq, ?), name=COALESCE(?, name), bundles=?, quantity=?, price=?,
              seen_at=MAX(COALESCE(seen_at,0), COALESCE(?,0)), last_seen=?, owner=?, title=?, channel=?, room=?
              WHERE world=? AND shop_id=? AND item_id=? AND variant=? AND unit_price IS ? AND per_bundle IS ? AND listed_at IS ?""",
                    (L.get("seq"), L.get("name"), bundles, qty, L.get("price"), L.get("seen_at"), t, L.get("owner"),
                     L.get("title"), L.get("channel"), L.get("room"), *key))
    _touch_item(con, item_id, L.get("name"), t, feed=(fresh and source in ("feed", "feed_history")))
    return fresh


def sale_quantities(S):
    """Return (quantity, quantity_raw). quantity maps API 0/None to 1 for compatibility; quantity_raw is the raw API value or None if omitted."""
    if not isinstance(S, dict) or "quantity" not in S:
        return 1, None
    raw = num_or_none(S.get("quantity"))
    return (1 if not raw else int(raw)), (int(raw) if raw is not None else None)


def _upsert_sale_legacy(con, item_id, S):
    stats = S.get("stats")
    slots, slots_unk = slots_of(stats)
    qty, qty_raw = sale_quantities(S)
    _u = num_or_none(S.get("unit_price"))
    unit = int(_u) if _u is not None else -1
    shop = S.get("shop_id") or ""
    variant = stats_key(stats)
    sold_at = S.get("sold_at") or 0
    cur = con.execute("""INSERT OR IGNORE INTO sales(world,item_id,sold_at,unit_price,quantity,quantity_raw,time_to_sell,channel,room,
          shop_id,owner,title,variant,stats,slots,fetched_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (WORLD, item_id, sold_at, unit, qty, qty_raw, S.get("time_to_sell"),
                       S.get("channel"), S.get("room"), shop, S.get("owner"), S.get("title"),
                       variant, json.dumps(stats, sort_keys=True) if stats is not None else None, slots, now()))
    fresh = cur.rowcount == 1
    _flag_new_overflow("sales", S.get("unit_price"), fresh=fresh)
    if fresh and slots_unk:
        con.execute("UPDATE sales SET slots_unknown=1 WHERE id=last_insert_rowid()")
    if qty_raw is not None:
        # Fill or refresh raw on a re-sighted row (does not change compatibility quantity).
        con.execute("""UPDATE sales SET quantity_raw=?
              WHERE world=? AND item_id=? AND sold_at=? AND shop_id=? AND unit_price IS ? AND quantity=? AND variant=?""",
                    (qty_raw, WORLD, item_id, sold_at, shop, unit, qty, variant))
    return fresh


# ---- listing / sale identity (2026-12-03) ---------------------------------------------------------------
# Listings: the API's own id is the feed `seq` (unique per listing, even for identical items in one shop).
# Sales: the API exposes no id, so dup_idx = rank among identical rows in the response (see upsert_sale).
# The new code needs the migrated schema (collector/migrate_listing_id.py). On an unmigrated DB the legacy
# natural-key upserts are used so nothing breaks while the migration is pending.
_NEW_SCHEMA = False
_NAT = "world=? AND shop_id=? AND item_id=? AND variant=? AND unit_price IS ? AND per_bundle IS ? AND listed_at IS ?"


def _new_schema(con):
    global _NEW_SCHEMA
    if not _NEW_SCHEMA:
        _NEW_SCHEMA = (_has_col(con, "sales", "dup_idx")
                       and any(r[1] == "ux_listings_world_seq" for r in con.execute("PRAGMA index_list(listings)")))
    return _NEW_SCHEMA


_BATCHES = {}   # (kind, item_id, cursor) -> {key: count}; carries identical-row ranks across API pages


def batch_for(kind, item_id, cursor):
    """Counter dict for one pull. A page fetched with `cursor` continues the batch saved for that cursor, so a
    group of identical rows split across two API pages is numbered once. No cursor = first page = fresh batch."""
    if cursor is None or cursor == "":
        return {}
    return _BATCHES.pop((kind, item_id, str(cursor)), None) or {}


def batch_save(kind, item_id, next_cursor, batch):
    if next_cursor is None or next_cursor == "":
        return
    if len(_BATCHES) > 500:
        _BATCHES.clear()
    _BATCHES[(kind, item_id, str(next_cursor))] = batch


def upsert_listing(con, L, item_id=None, source="feed", batch=None, observed_at=None):
    """Insert or refresh one listing. Returns True if it was new.
    Identity: (world, seq) when the API row has a seq (feed). Without a seq (item listings endpoint), the n-th
    identical row of a fetch (`batch` counts per natural key) maps to the n-th stored row with that natural key,
    or becomes a new seq-less row. A seq row first claims an older seq-less row with the same natural key.
    observed_at: use for backfills from an old payload so first/last_seen are not stamped with now."""
    if not _new_schema(con):
        return _upsert_listing_legacy(con, L, item_id, source)
    t = observed_at or now()
    item_id = L.get("item_id", item_id)
    stats = L.get("stats")
    slots, slots_unk = slots_of(stats)
    per_bundle, bundles = L.get("per_bundle"), L.get("bundles")
    qty = per_bundle * bundles if isinstance(per_bundle, int) and isinstance(bundles, int) else None
    area = json.dumps(L["area"]) if L.get("area") is not None else None
    key = (WORLD, L.get("shop_id") or "", item_id, stats_key(stats), L.get("unit_price") if L.get("unit_price") is not None else -1,
           per_bundle if per_bundle is not None else 1, L.get("listed_at") or 0)
    seq = L.get("seq")
    row = None
    if seq is not None:
        row = con.execute("SELECT id FROM listings WHERE world=? AND seq=?", (WORLD, seq)).fetchone()
        if row is None:
            row = con.execute(f"SELECT id FROM listings WHERE {_NAT} AND seq IS NULL ORDER BY id LIMIT 1", key).fetchone()
    else:
        n = 0
        if batch is not None:
            n = batch.get(key, 0)
            batch[key] = n + 1
        row = con.execute(f"SELECT id FROM listings WHERE {_NAT} ORDER BY id LIMIT 1 OFFSET ?", (*key, n)).fetchone()
    fresh = row is None
    if fresh:
        con.execute("""INSERT INTO listings(world,shop_id,item_id,variant,unit_price,per_bundle,listed_at,
              name,seq,stats,slots,price,bundles,quantity,channel,room,owner,title,x,y,area,seen_at,first_seen,last_seen,source)
              VALUES(?,?,?,?,?,?,?, ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (*key, L.get("name"), seq, json.dumps(stats, sort_keys=True) if stats is not None else None,
                     slots, L.get("price"), bundles, qty, L.get("channel"), L.get("room"), L.get("owner"), L.get("title"),
                     L.get("x"), L.get("y"), area, L.get("seen_at"), t, t, source))
        if slots_unk:
            con.execute("UPDATE listings SET slots_unknown=1 WHERE id=last_insert_rowid()")
    else:
        con.execute("""UPDATE listings SET seq=COALESCE(seq, ?), name=COALESCE(?, name), bundles=?, quantity=?, price=?,
              seen_at=MAX(COALESCE(seen_at,0), COALESCE(?,0)), last_seen=MAX(last_seen, ?), owner=?, title=?, channel=?, room=?
              WHERE id=?""",
                    (seq, L.get("name"), bundles, qty, L.get("price"), L.get("seen_at"), t, L.get("owner"),
                     L.get("title"), L.get("channel"), L.get("room"), row[0]))
    _flag_new_overflow("listings", L.get("unit_price"), L.get("price"), fresh=fresh)
    _touch_item(con, item_id, L.get("name"), t, feed=(fresh and source in ("feed", "feed_history")))
    return fresh


def sale_quantities(S):
    """Return (quantity, quantity_raw). quantity maps API 0/None to 1 for compatibility; quantity_raw is the raw API value or None if omitted."""
    if not isinstance(S, dict) or "quantity" not in S:
        return 1, None
    raw = num_or_none(S.get("quantity"))
    return (1 if not raw else int(raw)), (int(raw) if raw is not None else None)


def upsert_sale(con, item_id, S, batch=None):
    """Insert one sale. The sales API has no sale id, so identical rows (same sold_at, shop, price, qty, roll)
    are told apart by dup_idx = their rank in the newest-first response. `batch` (one dict per pull, shared
    across its pages via batch_for/batch_save) counts each key; without a batch every row gets dup_idx 0.
    Re-fetching the same rows maps them to the same dup_idx, so nothing is double counted."""
    if not _new_schema(con):
        return _upsert_sale_legacy(con, item_id, S)
    stats = S.get("stats")
    slots, slots_unk = slots_of(stats)
    qty, qty_raw = sale_quantities(S)
    _u = num_or_none(S.get("unit_price"))
    unit = int(_u) if _u is not None else -1
    shop = S.get("shop_id") or ""
    variant = stats_key(stats)
    sold_at = S.get("sold_at") or 0
    dup = 0
    if batch is not None:
        bk = (item_id, sold_at, shop, unit, qty, variant)
        dup = batch.get(bk, 0)
        batch[bk] = dup + 1
    cur = con.execute("""INSERT OR IGNORE INTO sales(world,item_id,sold_at,unit_price,quantity,quantity_raw,time_to_sell,channel,room,
          shop_id,owner,title,variant,stats,slots,fetched_at,dup_idx) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (WORLD, item_id, sold_at, unit, qty, qty_raw, S.get("time_to_sell"),
                       S.get("channel"), S.get("room"), shop, S.get("owner"), S.get("title"),
                       variant, json.dumps(stats, sort_keys=True) if stats is not None else None, slots, now(), dup))
    fresh = cur.rowcount == 1
    _flag_new_overflow("sales", S.get("unit_price"), fresh=fresh)
    if fresh and dup == 5:
        _burst_ingest["groups"] += 1
    if fresh and dup >= 5:
        _burst_ingest["extra_rows"] += 1
    if fresh and slots_unk:
        con.execute("UPDATE sales SET slots_unknown=1 WHERE id=last_insert_rowid()")
    if qty_raw is not None:
        # Fill or refresh raw on a re-sighted row (does not change compatibility quantity).
        con.execute("""UPDATE sales SET quantity_raw=?
              WHERE world=? AND item_id=? AND sold_at=? AND shop_id=? AND unit_price IS ? AND quantity=? AND variant=? AND dup_idx=?""",
                    (qty_raw, WORLD, item_id, sold_at, shop, unit, qty, variant, dup))
    return fresh


def backfill_quantity_raw(con, paths=None):
    """Set sales.quantity_raw from locally stored API payloads only. Never calls the API.
    Returns dict with totals. Safe to run more than once (only fills or updates from payload)."""
    from pathlib import Path
    default_paths = [
        "/workspace/maple/flip-scout/brief-data/reprio_api_sales_sample.json",
        "/workspace/maple/flip-scout/brief-data/reprio_sales_extended.json",
        "/workspace/maple/flip-scout/brief-data/reprio_api_add_sample.json",
        "/workspace/maple/flip-scout/brief-data/reprio_api_keep_sample.json",
        "/tmp/wc_api_sales.json",
    ]
    payload_rows = 0
    unique = {}  # key -> raw qty; prefer a raw 0 over a later 1 for the same key
    used_files = []
    for path in (paths if paths is not None else default_paths):
        pth = Path(path)
        if not pth.is_file():
            continue
        try:
            data = json.loads(pth.read_text(encoding="utf-8"))
        except Exception:
            continue
        n_before = payload_rows
        for item_id, S in _iter_local_sales_payloads(data):
            if not isinstance(S, dict) or "quantity" not in S:
                continue
            qty, raw = sale_quantities(S)
            unit = S.get("unit_price") if S.get("unit_price") is not None else -1
            key = (WORLD, int(item_id), S.get("sold_at") or 0, S.get("shop_id") or "", unit, qty, stats_key(S.get("stats")))
            payload_rows += 1
            if key not in unique or (unique[key] not in (0, "0") and raw == 0):
                unique[key] = raw
        if payload_rows > n_before:
            used_files.append(str(pth))
    matched = 0
    for key, raw in unique.items():
        world, item_id, sold_at, shop, unit, qty, variant = key
        cur = con.execute(
            """UPDATE sales SET quantity_raw=?
               WHERE world=? AND item_id=? AND sold_at=? AND shop_id=? AND unit_price IS ?
                 AND quantity=? AND variant=?""",
            (raw, world, item_id, sold_at, shop, unit, qty, variant))
        matched += cur.rowcount
    total = con.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    filled = con.execute("SELECT COUNT(*) FROM sales WHERE quantity_raw IS NOT NULL").fetchone()[0]
    return {"payload_rows": payload_rows, "unique_payloads": len(unique), "matched": matched,
            "sales_total": total, "sales_with_raw": filled, "files": used_files}


def _iter_local_sales_payloads(data):
    """Yield (item_id, sale_dict) from the Flip Scout / Historian local dump shapes."""
    if isinstance(data, dict):
        # {item_id: {"sales": [...]}} or {item_id: [sale, ...]}
        for k, v in data.items():
            try:
                iid = int(k)
            except (TypeError, ValueError):
                if k == "sales" and isinstance(v, list):
                    for S in v:
                        if isinstance(S, dict):
                            yield S.get("item_id"), S
                else:
                    yield from _iter_local_sales_payloads(v)
                continue
            if isinstance(v, dict) and isinstance(v.get("sales"), list):
                for S in v["sales"]:
                    if isinstance(S, dict):
                        yield iid, S
            elif isinstance(v, list):
                for S in v:
                    if isinstance(S, dict) and ("sold_at" in S or "quantity" in S):
                        yield iid, S
    elif isinstance(data, list):
        for S in data:
            if isinstance(S, dict) and "sold_at" in S:
                yield S.get("item_id"), S


def enforce_do_not_restore(con):
    """Keep Progression Advisor 471-484 (and any later marker) cancelled. Returns how many were re-cancelled."""
    raw = kv_get(con, "do_not_restore_requests") or ""
    ids = []
    for part in raw.replace(",", " ").split():
        if "-" in part:
            a, b = part.split("-", 1)
            try:
                ids.extend(range(int(a), int(b) + 1))
            except ValueError:
                pass
        else:
            try:
                ids.append(int(part))
            except ValueError:
                pass
    if not ids:
        return 0
    q = ",".join("?" * len(ids))
    cur = con.execute(
        f"""UPDATE requests SET status='cancelled',
               result='cancelled by Progression Advisor: crafting paused',
               done_at=COALESCE(done_at, ?)
            WHERE id IN ({q}) AND status IN ('queued','running')""",
        (now(), *ids))
    return cur.rowcount


def upsert_price(con, P, days, generated_at, maintenance, asked=None):
    """API-DOCS-1206: typical may be a number, null, 'too few sales (n)' text or a roll-range object: only a real
    number is stored as typical; anything else -> NULL + typical_flag. A `copy` block (from stats=) goes to price_copy."""
    cw = P.get("cheapest_where") or {}
    typ, tflag, rlo, rhi = split_typical(P.get("typical"))
    N = lambda k: (lambda v: int(v) if v is not None else None)(num_or_none(P.get(k)))
    cur = con.execute("""INSERT OR IGNORE INTO price_summaries(world,item_id,name,days,generated_at,typical,sales,sales_30d,
          listings,stores,channels,cheapest_unit,cheapest_channel,cheapest_room,cheapest_owner,cheapest_seen_at,
          newest_seen_at,maintenance,fetched_at,typical_flag,roll_min,roll_max) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (WORLD, P["item_id"], P.get("name"), days, generated_at, typ, N("sales"),
                       N("sales_30d"), N("listings"), N("stores"), N("channels"), N("cheapest_unit"),
                       cw.get("channel"), cw.get("room"), cw.get("owner"), cw.get("seen_at"), P.get("newest_seen_at"),
                       1 if maintenance else 0, now(), tflag, rlo, rhi))
    if P.get("name"):
        _touch_item(con, P["item_id"], P.get("name"), now())
    if isinstance(P.get("copy"), dict):
        upsert_price_copy(con, P["item_id"], P.get("name"), P["copy"], asked, generated_at)
    return cur.rowcount == 1


def upsert_price_copy(con, item_id, name, C, asked, generated_at):
    """One exact-copy price (/v1/prices?stats=). typical NULL = under 3 sales (or text/unreadable) = NO price.
    A numeric copy.typical is still discarded when copy.sales is present and < MIN_COPY_SALES.
    `asked` is stored in canonical form so lookup does not depend on key order or aliases."""
    typ, tflag, rlo, rhi = split_typical(C.get("typical"))
    n = num_or_none(C.get("sales"))
    typ, too_few = enforce_min_copy_sales(typ, n)
    if typ is None and not tflag:
        tflag = f"too few sales ({int(n)})" if n is not None else "too few sales"
    st = C.get("stats") if isinstance(C.get("stats"), dict) else None
    _s, unk = slots_of(st)
    asked_c = canonical_asked(asked) if asked else copy_asked(st or {})
    cur = con.execute("""INSERT OR IGNORE INTO price_copy(world,item_id,name,asked,stats,stats_key,typical,sales,too_few,typical_flag,
          slots_unknown,roll_min,roll_max,days,generated_at,fetched_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (WORLD, item_id, name, asked_c, json.dumps(st, sort_keys=True) if st is not None else None, stats_key(st),
                       int(typ) if typ is not None else None, int(n) if n is not None else None,
                       1 if typ is None else 0, tflag, unk, rlo, rhi, num_or_none(C.get("days")), generated_at, now()))
    return cur.rowcount == 1


def upsert_smega(con, M):
    cur = con.execute("""INSERT OR IGNORE INTO smegas(id,world,at,ch,kind,sender,text,item_id,item_name,item,intent,price,fetched_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (M.get("id"), WORLD, M.get("at"), M.get("ch"), M.get("kind"), M.get("sender"), M.get("text"),
                       M.get("item_id"), M.get("item_name"), json.dumps(M.get("item")) if M.get("item") is not None else None,
                       M.get("intent"), M.get("price"), now()))
    return cur.rowcount == 1


def check_world(body):
    w = body.get("world") if isinstance(body, dict) else None
    if w is not None and w != WORLD:
        raise ApiError(0, f"unexpected world {w!r} in response; refusing to store")
