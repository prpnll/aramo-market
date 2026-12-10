import json
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import sync


class SyncGuard(unittest.TestCase):
    def setUp(self):
        d = Path(tempfile.mkdtemp())
        db = d / "m.db"
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE sales (item_id INTEGER, sold_at INTEGER, unit_price INTEGER)")
        con.commit(); con.close()
        live = d / "live.json"
        live.write_text(json.dumps({"fetched_at": 1, "alerts": [{"id": 1, "item_id": 5, "max_price": 300000, "active": False}]}))
        self.guard = d / "guard.json"
        for p in (mock.patch.object(sync.L, "MARKET_DB", db), mock.patch.object(sync, "LIVE", live),
                  mock.patch.object(sync, "LABELS", d / "none.json"), mock.patch.object(sync, "GUARD", self.guard)):
            p.start(); self.addCleanup(p.stop)

    def write(self, at, mode="watch", entry=None):
        self.guard.write_text(json.dumps({"at": at, "mode": mode, "alerts": {"1": entry or {}}}))

    def test_guard_fields_present(self):
        self.write(int(time.time()) - 60, entry={"cap": 228000, "hold": None, "n7": 7, "rate": 1.0, "held": 1})
        p = sync.alerts_payload()
        r = p["alerts"][0]
        self.assertEqual(r["guard_cap_now"], 228000)
        self.assertEqual(r["guard_mode"], "watch")
        self.assertEqual(r["guard_reason"], "limit 228,000 from 7 sales, ~1.0/day, holding 1")
        self.assertIsNotNone(p["guard_at"])

    def test_guard_hold_reason(self):
        self.write(int(time.time()) - 60, mode="live", entry={"cap": None, "hold": "market falling ~9%/day"})
        r = sync.alerts_payload()["alerts"][0]
        self.assertIsNone(r["guard_cap_now"])
        self.assertEqual(r["guard_reason"], "market falling ~9%/day")
        self.assertEqual(r["guard_mode"], "live")

    def test_guard_stale_gives_none(self):
        self.write(int(time.time()) - 1000, entry={"cap": 228000, "hold": None, "n7": 7, "rate": 1.0, "held": 0})
        r = sync.alerts_payload()["alerts"][0]
        self.assertIsNone(r["guard_mode"])
        self.assertIsNone(r["guard_cap_now"])


if __name__ == "__main__":
    unittest.main()
