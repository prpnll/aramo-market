"""Build site-preview/hit-cards.html: the merged Discord + aramoflips hit card, using
the real Dec 8 hits from the site database, enriched from the local market.db copy.

Run: python3 -I site-preview/build_preview.py
Read-only on market.db. Writes only site-preview/hit-cards.html and site-preview/data/enriched.json.
"""
import html, json, math, sqlite3, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT.parent / "data" / "market.db"
FEE = 0.03  # store fee, floored per sale (context.md)

hits = json.loads((ROOT / "data" / "hits-2026-12-08.json").read_text())
icons_map = json.loads((ROOT / "assets" / "icons-map.json").read_text())
icons_css = (ROOT / "assets" / "icons.css").read_text()
ALR = json.loads((ROOT / "data" / "alerts-resale.json").read_text())

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row

STAT_LABEL = {"watk": "W.ATK", "matk": "M.ATK", "str": "STR", "dex": "DEX", "int": "INT", "luk": "LUK",
              "wdef": "W.DEF", "mdef": "M.DEF", "acc": "Accuracy", "avoid": "Avoid", "speed": "Speed",
              "jump": "Jump", "hp": "HP", "mp": "MP", "crit_rate": "Crit rate", "crit_damage": "Crit dmg"}
SUB_LABEL = {"capes": "Cape", "shields": "Shield", "pet": "Pet scroll"}


def listing_for(h):
    """The collector's own copy of the listing the alert fired on."""
    return con.execute(
        """SELECT quantity, per_bundle, bundles, stats, slots, title, x, y, area, listed_at, seen_at
           FROM listings WHERE item_id=? AND owner=? AND unit_price=? AND channel=? AND room=?
             AND first_seen <= ? + 900 AND last_seen >= ? - 3600
           ORDER BY ABS(first_seen - ?) LIMIT 1""",
        (h["item_id"], h["owner"], h["unit_price"], h["channel"], h["room"], h["at"], h["at"], h["at"])).fetchone()


def usual_for(h):
    """30-day typical price as mesos.watch reported it closest before the hit."""
    r = con.execute(
        """SELECT typical, sales_30d, generated_at FROM price_summaries
           WHERE item_id=? AND days=30 AND generated_at <= ? AND typical IS NOT NULL
           ORDER BY generated_at DESC LIMIT 1""", (h["item_id"], h["at"])).fetchone()
    return r


def item_info(item_id):
    return con.execute("SELECT category, subcategory FROM items WHERE item_id=?", (item_id,)).fetchone()


def k(n):
    """Short mesos the way Discord shows them: 56k, 1.05m."""
    if n is None:
        return "?"
    if n >= 1_000_000:
        v = n / 1_000_000
        return (f"{v:.2f}".rstrip("0").rstrip(".")) + "m"
    if n >= 1000:
        return f"{round(n / 1000):,}k" if n % 1000 >= 0 else ""
    return str(n)


enriched = []
for h in hits:
    L = listing_for(h)
    A = ALR["alerts"].get(str(h["alert_id"]), {})
    I = item_info(h["item_id"])
    stats = json.loads(L["stats"]) if L and L["stats"] else None
    area = json.loads(L["area"]) if L and L["area"] else None
    qty = max((L["quantity"] if L else 0) or 0, h.get("shop_qty") or 0, 1)
    usual = A.get("resale")  # the site's resale price from its profit check
    net = math.floor(usual * (1 - FEE)) if usual else None
    profit = (net - h["unit_price"]) if net else None
    pct = (profit / h["unit_price"] * 100) if profit is not None else None
    vs = ((h["unit_price"] - usual) / usual * 100) if usual else None
    enriched.append(dict(h, qty=qty, stats=stats, slots=(L["slots"] if L else None), title=(L["title"] if L else None),
                         x=(L["x"] if L else None), y=(L["y"] if L else None), area=area,
                         usual=usual, net=net, profit=profit, pct=pct, vs=vs,
                         category=(I["category"] if I else None), sub=(I["subcategory"] if I else None),
                         matched=bool(L)))

(ROOT / "data" / "enriched.json").write_text(json.dumps(enriched, indent=1))

e = html.escape


def icon(name):
    i = icons_map.get(name.strip().lower())
    return f'<span class="ic i{i}" aria-hidden="true"></span>' if i is not None else '<span class="ic-none" aria-hidden="true"></span>'


def minimap(h):
    if not h["area"] or h["x"] is None:
        return '<div class="map none">Shop position UNKNOWN</div>'
    l, t, r, b = h["area"]
    px = max(3, min(97, (h["x"] - l) / ((r - l) or 1) * 100))
    py = max(8, min(92, (h["y"] - t) / ((b - t) or 1) * 100))
    return (f'<div class="map" role="img" aria-label="Shop position in the room">'
            f'<div class="floor f1"></div><div class="floor f2"></div><div class="floor f3"></div>'
            f'<span class="dot" style="left:{px:.0f}%;top:{py:.0f}%"></span></div>')


def kind_line(h):
    if h["category"] == "equips":
        return SUB_LABEL.get(h["sub"], (h["sub"] or "Equip").rstrip("s").title())
    return "Use"


def vs_line(h):
    if h["usual"] is None:
        return '<div class="vs unk">Resale price UNKNOWN</div>'
    v = h["vs"]
    if v <= -3:
        return f'<div class="vs good">{abs(v):.0f}% under resale {k(h["usual"])}</div>'
    if v >= 3:
        return f'<div class="vs over">{v:.0f}% over resale {k(h["usual"])}</div>'
    return f'<div class="vs">About resale {k(h["usual"])}</div>'


def stats_block(h):
    if not h["stats"]:
        return ""
    rows = []
    for key, val in h["stats"].items():
        if key == "slots" or not val:
            continue
        rows.append(f'<div class="st"><span>{STAT_LABEL.get(key, key)}</span><b>+{val}</b></div>')
    if h["slots"] is not None:
        rows.append(f'<div class="st slots"><span>Slots</span><b>{h["slots"]}</b></div>')
    return f'<div class="stats">{"".join(rows)}</div>' if rows else ""


def profit_block(h):
    if h["profit"] is None:
        return '<div class="profit unk"><span class="pl">Profit</span><b>UNKNOWN</b><span class="ps">no resale price</span></div>'
    p = h["profit"]
    cls = "pos" if p > 0 and h["pct"] >= 3 else ("thin" if p > 0 else "neg")
    sign = "+" if p > 0 else "−"
    return (f'<div class="profit {cls}"><span class="pl">Est. profit each</span>'
            f'<b>{sign}{abs(p):,}</b><span class="pp">{sign}{abs(h["pct"]):.1f}%</span>'
            f'<span class="ps">resale {h["usual"]:,} − 3% fee = {h["net"]:,}</span></div>')


def card(h):
    qty_badge = f'<span class="qty" aria-label="{h["qty"]} in this shop">{h["qty"]}</span>' if h["qty"] and h["qty"] > 1 else ""
    when = time.strftime("%H:%M", time.localtime(h["at"]))
    title = f'“{e(h["title"])}”' if h["title"] else '<span class="unk">shop title UNKNOWN</span>'
    return f'''
<article class="card">
  <header class="where">
    <div class="loc ch"><span>CH</span><b>{h["channel"]}</b></div>
    <div class="loc rm"><span>ROOM</span><b>{h["room"]}</b></div>
    <div class="price"><span class="coin" aria-hidden="true"></span><b>{h["unit_price"]:,}</b><span class="each">each</span></div>
  </header>
  <div class="item">
    <div class="iconwrap">{icon(h["name"])}{qty_badge}</div>
    <div class="iname"><h3>{e(h["name"])}</h3><div class="kind">{kind_line(h)}{f' · {h["qty"]} in shop' if h["qty"] > 1 else ''}</div>{vs_line(h)}</div>
  </div>
  {stats_block(h)}
  {profit_block(h)}
  <div class="seller">
    {minimap(h)}
    <div class="who"><b>{e(h["owner"])}</b><span class="shoptitle">{title}</span>
      <span class="meta">{when} · alert {h["alert_id"]} · cap {h["cap"]:,}</span></div>
  </div>
  <div class="btns" role="group" aria-label="What did you do?">
    <button class="b-buy" type="button">I bought it</button><button type="button">Missed</button><button type="button">Ignore</button>
  </div>
</article>'''


cards = "\n".join(card(h) for h in enriched)
matched = sum(h["matched"] for h in enriched)

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hit card preview</title>
<style>
{icons_css}
:root{{--bg:#101418;--card:#1a2027;--card2:#141a20;--line:#2a333d;--text:#e8edf2;--dim:#8d9aa7;
 --ch:#f5b942;--chtext:#3a2600;--rm:#5fdcb0;--rmtext:#06372a;--gold:#f2c14e;--pos:#4fd18b;--neg:#ff6b6b;--amb:#f0b44c;--blue:#6fb8ff}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.35 system-ui,-apple-system,Segoe UI,sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:16px}}
.top h1{{font-size:20px;margin:4px 0}} .top p{{color:var(--dim);margin:4px 0 14px;font-size:13px;max-width:780px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:10px}}
.where{{display:flex;gap:8px;align-items:stretch}}
.loc{{border-radius:10px;padding:4px 10px;display:flex;align-items:baseline;gap:6px;min-width:84px;justify-content:center}}
.loc span{{font-size:12px;font-weight:700;opacity:.75}} .loc b{{font-size:28px;line-height:1.1}}
.ch{{background:var(--ch);color:var(--chtext)}} .rm{{background:var(--rm);color:var(--rmtext)}}
.price{{margin-left:auto;display:flex;align-items:center;gap:6px}}
.price b{{font-size:24px;font-variant-numeric:tabular-nums}} .each{{color:var(--dim);font-size:12px}}
.coin{{width:16px;height:16px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ffe58a,var(--gold) 55%,#b8860b);display:inline-block}}
.item{{display:flex;gap:10px;align-items:flex-start}}
.iconwrap{{position:relative;width:44px;height:44px;flex:none;background:var(--card2);border-radius:10px;display:flex;align-items:center;justify-content:center}}
.ic{{width:32px;height:32px;background-size:contain;background-repeat:no-repeat;background-position:center}}
.ic-none{{width:20px;height:20px;border:2px dashed var(--line);border-radius:6px}}
.qty{{position:absolute;right:-6px;bottom:-6px;background:#0b0f13;border:1px solid var(--line);border-radius:9px;font-size:12px;font-weight:700;padding:0 6px;line-height:18px}}
.iname h3{{margin:0;font-size:17px}} .kind{{color:var(--dim);font-size:13px}}
.vs{{font-size:13px;color:var(--dim);margin-top:2px}} .vs.good{{color:var(--pos);font-weight:600}} .vs.over{{color:var(--amb)}} .unk{{color:var(--dim);font-style:italic}}
.stats{{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:4px 12px;background:var(--card2);border-radius:10px;padding:8px 10px}}
.st{{display:flex;justify-content:space-between;font-size:14px}} .st span{{color:var(--dim)}} .st b{{color:var(--blue)}} .st.slots b{{color:var(--text)}}
.profit{{display:grid;grid-template-columns:auto auto 1fr;align-items:baseline;gap:2px 10px;border-radius:10px;padding:8px 10px;background:var(--card2);border-left:4px solid var(--line)}}
.profit .pl{{grid-column:1/-1;font-size:12px;color:var(--dim)}} .profit b{{font-size:24px;font-variant-numeric:tabular-nums}} .profit .pp{{font-size:15px;font-weight:600}}
.profit .ps{{grid-column:1/-1;font-size:12px;color:var(--dim)}}
.profit.pos{{border-color:var(--pos)}} .profit.pos b,.profit.pos .pp{{color:var(--pos)}}
.profit.thin{{border-color:var(--amb)}} .profit.thin b,.profit.thin .pp{{color:var(--amb)}}
.profit.neg{{border-color:var(--neg)}} .profit.neg b,.profit.neg .pp{{color:var(--neg)}}
.seller{{display:flex;gap:10px;align-items:center}}
.map{{position:relative;width:120px;height:64px;flex:none;border-radius:8px;background:linear-gradient(#4c86d8,#7fb2ee);overflow:hidden}}
.map.none{{display:flex;align-items:center;justify-content:center;font-size:11px;color:#dfe9f5;text-align:center;padding:4px}}
.floor{{position:absolute;left:8%;right:8%;height:4px;background:#6b4f2a;border-radius:2px}} .f1{{top:30%}} .f2{{top:58%}} .f3{{top:88%;left:0;right:0;height:8px}}
.dot{{position:absolute;width:11px;height:11px;margin:-5px 0 0 -5px;border-radius:50%;background:#ff3b3b;border:2px solid #fff;box-shadow:0 0 0 2px rgba(255,59,59,.35)}}
.who{{display:flex;flex-direction:column;min-width:0}} .who b{{font-size:15px}} .shoptitle{{color:var(--dim);font-size:13px;overflow-wrap:anywhere}}
.meta{{color:var(--dim);font-size:12px;margin-top:2px}}
.btns{{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:8px}}
.btns button{{min-height:44px;border-radius:10px;border:1px solid var(--line);background:#222a33;color:var(--text);font:600 15px system-ui,sans-serif;cursor:pointer}}
.btns .b-buy{{background:#1f4d36;border-color:#2f7a55}}
@media (max-width:520px){{.wrap{{padding:12px 16px}} .grid{{grid-template-columns:1fr}} .loc b{{font-size:24px}} .price b{{font-size:21px}}}}
</style></head>
<body><div class="wrap">
<div class="top"><h1>Hit card preview · {len(enriched)} real hits from Dec 8, 2026</h1>
<p>Preview only: not on aramoflips.com and the buttons do nothing. Stats, slots, quantity, shop title and map position come from the collector's own copy of each listing ({matched} of {len(enriched)} matched). Resale is the site's own resale price from its profit check at {ALR["check_at"]}, the same number the live site uses. Est. profit = resale minus the 3% store fee, minus the listing price. On the live site the line will also show mesos.watch's "usual" price, as Discord does. The map is a simple drawing of the room with the shop's real position, not the game artwork.</p></div>
<div class="grid">{cards}</div>
</div></body></html>'''

(ROOT / "hit-cards.html").write_text(page)
print(f"wrote hit-cards.html: {len(enriched)} cards, {matched} matched to listings, "
      f"{sum(h['usual'] is not None for h in enriched)} with usual price, {sum(bool(h['stats']) for h in enriched)} with stats")
