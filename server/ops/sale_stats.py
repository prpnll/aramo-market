"""Drops sale records whose crit stat went missing.

Since the Dec 9 patch, mesos.watch leaves crit_rate / crit_damage out of more than half of the sale records for gloves and
claws (Work Gloves: 1,883 of 1,895 sales showed it before the patch, 255 of 758 after). Read as "0 crit", a 1.2M 2-crit
glove looks like the 2k plain one. An item that nearly always showed a crit stat before the patch must show it now;
otherwise the copy is UNKNOWN and is left out of every price.
"""
from __future__ import annotations
import json
from pathlib import Path

CRIT = ("crit_rate", "crit_damage")


def basis(con, patch_ts: int, cache: Path = None) -> dict:
    """{item_id: [sales, with crit_rate, with crit_damage]} for the week before the patch. That week never changes: cached."""
    if cache:
        try:
            return {int(k): v for k, v in json.loads(Path(cache).read_text()).items()}
        except (OSError, ValueError):
            pass
    out = {}
    for i, n, r, d in con.execute(
            "SELECT item_id, COUNT(*), SUM(stats LIKE '%\"crit_rate\"%'), SUM(stats LIKE '%\"crit_damage\"%') FROM sales "
            "WHERE item_id BETWEEN 1000000 AND 1999999 AND sold_at BETWEEN ? AND ? AND stats LIKE '%\"slots\"%' GROUP BY item_id",
            (patch_ts - 7 * 86400, patch_ts)):
        out[i] = [n, r or 0, d or 0]
    if cache and out:
        try:
            Path(cache).write_text(json.dumps(out))
        except OSError:
            pass
    return out


def needed(item_id: int, all_stats, base: dict) -> list:
    """Crit stats a sale of this item must show. Without 10 pre-patch sales to judge by, any crit seen now makes it needed."""
    b = base.get(item_id)
    if b and b[0] >= 10:
        return [k for k, n in zip(CRIT, b[1:]) if n / b[0] >= 0.9]
    return [k for k in CRIT if any(k in s for s in all_stats)]


def complete(stats: dict, need: list) -> bool:
    return all(k in stats for k in need)
