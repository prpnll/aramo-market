"""Build site-preview/hit-cards.html: the merged Discord + aramoflips hit card, using
the real Dec 8 hits from the site database, enriched from the local market.db copy.

Run: python3 -I site-preview/build_preview.py
Read-only on market.db. Writes only site-preview/hit-cards.html and site-preview/data/enriched.json.
"""
import base64, html, json, math, sqlite3, time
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


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()



def icon(h):
    f = ROOT / "assets" / "icons" / f"{h['item_id']}.png"
    return f'<img class="ic" src="{b64(f, "image/png")}" alt="">' if f.exists() else '<span class="ic-none" aria-hidden="true"></span>'


# mesos.watch's own room bounds (from its minimap script): rooms 1-6 and 13-16 share one layout, the rest another.
ROOM_A, ROOM_B, DOT_LIFT = (-478, -586, 1018, 114), (-688, 805, 778, 1595), 24


MAPS = {n: b64(ROOT / "assets" / "minimap" / f"room{n}.webp", "image/webp") for n in range(1, 21)}


def minimap(h):
    r = h["room"]
    if not r or r not in MAPS:
        return '<div class="map none">Map UNKNOWN for this room</div>'
    l, t, rr, b = ROOM_A if (r <= 6 or 13 <= r <= 16) else ROOM_B
    dot = ""
    if h["x"] is not None and h["y"] is not None:
        px = max(2, min(98, (h["x"] - l) / (rr - l) * 100))
        py = max(2, min(98, (h["y"] - DOT_LIFT - t) / (b - t) * 100))
        dot = f'<span class="dot" style="left:{px:.1f}%;top:{py:.1f}%"></span>'
    else:
        dot = '<span class="nodot">shop spot UNKNOWN</span>'
    return (f'<div class="map" style="aspect-ratio:{rr - l}/{b - t}" role="img" aria-label="FM room {r} map with the shop marked">'
            f'<img src="{MAPS[r]}" alt="">{dot}</div>')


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
    return (f'<div class="profit {cls}"><b>{sign}{abs(p):,}</b> <span class="pp">{sign}{abs(h["pct"]):.1f}%</span> '
            f'<span class="ps">est. profit · resale {h["usual"]:,} − 3% = {h["net"]:,}</span></div>')


def card(h):
    qty_badge = f'<span class="qty" aria-label="{h["qty"]} in this shop">{h["qty"]}</span>' if h["qty"] and h["qty"] > 1 else ""
    when = time.strftime("%H:%M", time.localtime(h["at"]))
    title = f'“{e(h["title"])}”' if h["title"] else '<span class="unk">shop title UNKNOWN</span>'
    return f'''
<article class="card">
  <header class="where">
    <div class="loc ch"><span>CH</span><b>{h["channel"]}</b></div>
    <div class="loc rm"><span>FM ROOM</span><b>{h["room"]}</b></div>
  </header>
  {minimap(h)}
  <div class="who"><b>{e(h["owner"])}</b> <span class="shoptitle">{title}</span></div>
  <div class="item">
    <div class="iconwrap">{icon(h)}{qty_badge}</div>
    <div class="iname"><h3>{e(h["name"])}</h3>
      <div class="kind"><span class="pr"><span class="coin" aria-hidden="true"></span>{h["unit_price"]:,}</span> each · {kind_line(h)}{f' · {h["qty"]} in shop' if h["qty"] > 1 else ''}</div>
      {vs_line(h)}</div>
  </div>
  {stats_block(h)}
  {profit_block(h)}
  <div class="meta">{when} · alert {h["alert_id"]} · cap {h["cap"]:,}</div>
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
.where{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
.loc{{border-radius:12px;padding:6px 12px;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.loc span{{font-size:12px;font-weight:800;letter-spacing:.06em;opacity:.75}} .loc b{{font-size:50px;line-height:1;font-variant-numeric:tabular-nums}}
.ch{{background:var(--ch);color:var(--chtext)}} .rm{{background:var(--rm);color:var(--rmtext)}}
.map{{position:relative;width:100%;max-height:200px;border-radius:12px;overflow:hidden;background:#0b0f13}} .map img{{display:block;width:100%;height:100%;object-fit:fill}}
.nodot{{position:absolute;left:8px;bottom:6px;font-size:12px;background:rgba(0,0,0,.6);padding:2px 6px;border-radius:6px}}
.map.none{{display:flex;align-items:center;justify-content:center;font-size:14px;color:#dfe9f5;text-align:center;padding:8px}}
.floor{{position:absolute;left:8%;right:8%;height:6px;background:#6b4f2a;border-radius:3px}} .f1{{top:30%}} .f2{{top:58%}} .f3{{top:88%;left:0;right:0;height:14%}}
.dot{{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:#ff2d2d;border:3px solid #fff;box-shadow:0 0 0 5px rgba(255,45,45,.35)}}
.who{{font-size:15px;margin-top:-2px}} .shoptitle{{color:var(--dim);font-size:13px;overflow-wrap:anywhere}}
.item{{display:flex;gap:12px;align-items:center;background:var(--card2);border-radius:12px;padding:8px 10px}}
.iconwrap{{position:relative;width:64px;height:64px;flex:none;background:#0b0f13;border:1px solid var(--line);border-radius:12px;display:flex;align-items:center;justify-content:center}}
.ic{{width:52px;height:52px;object-fit:contain;image-rendering:pixelated}}
.ic-none{{width:16px;height:16px;border:2px dashed var(--line);border-radius:5px}}
.qty{{position:absolute;right:-8px;bottom:-8px;background:var(--gold);color:#2a1d00;border-radius:10px;font-size:14px;font-weight:800;padding:0 7px;line-height:22px}}
.iname h3{{margin:0 0 2px;font-size:20px;line-height:1.2}} .kind{{color:var(--dim);font-size:12px}}
.pr{{color:var(--text);font-weight:600;font-variant-numeric:tabular-nums}}
.coin{{width:10px;height:10px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ffe58a,var(--gold) 55%,#b8860b);display:inline-block;margin-right:3px}}
.vs{{font-size:12px;color:var(--dim)}} .vs.good{{color:var(--pos);font-weight:600}} .vs.over{{color:var(--amb)}} .unk{{color:var(--dim);font-style:italic}}
.stats{{display:flex;flex-wrap:wrap;gap:2px 12px;font-size:12px}}
.st span{{color:var(--dim);margin-right:3px}} .st b{{color:var(--blue)}} .st.slots b{{color:var(--text)}}
.profit{{font-size:12px;border-left:3px solid var(--line);padding:2px 8px}}
.profit b{{font-size:15px;font-variant-numeric:tabular-nums}} .profit .pp{{font-weight:600}} .profit .ps{{color:var(--dim)}}
.profit.pos{{border-color:var(--pos)}} .profit.pos b,.profit.pos .pp{{color:var(--pos)}}
.profit.thin{{border-color:var(--amb)}} .profit.thin b,.profit.thin .pp{{color:var(--amb)}}
.profit.neg{{border-color:var(--neg)}} .profit.neg b,.profit.neg .pp{{color:var(--neg)}}
.meta{{color:var(--dim);font-size:11px}}
.btns{{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:8px}}
.btns button{{min-height:44px;border-radius:10px;border:1px solid var(--line);background:#222a33;color:var(--text);font:600 15px system-ui,sans-serif;cursor:pointer}}
.btns .b-buy{{background:#1f4d36;border-color:#2f7a55}}
@media (max-width:520px){{.wrap{{padding:12px 16px}} .grid{{grid-template-columns:1fr}} .loc b{{font-size:44px}}}}
</style></head>
<body><div class="wrap">
<div class="top"><h1>Hit card preview · {len(enriched)} real hits from Dec 8, 2026</h1>
<p>Preview only: not on aramoflips.com and the buttons do nothing. Stats, slots, quantity, shop title and map position come from the collector's own copy of each listing ({matched} of {len(enriched)} matched). Resale is the site's own resale price from its profit check at {ALR["check_at"]}, the same number the live site uses. Est. profit = resale minus the 3% store fee, minus the listing price. On the live site the line will also show mesos.watch's "usual" price, as Discord does. Maps and item icons are mesos.watch's real game art; the red dot uses the shop's x/y position the same way mesos.watch places it.</p></div>
<div class="grid">{cards}</div>
</div></body></html>'''

(ROOT / "hit-cards.html").write_text(page)
print(f"wrote hit-cards.html: {len(enriched)} cards, {matched} matched to listings, "
      f"{sum(h['usual'] is not None for h in enriched)} with usual price, {sum(bool(h['stats']) for h in enriched)} with stats")
