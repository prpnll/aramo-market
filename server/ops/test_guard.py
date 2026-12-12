import json
import os
import tempfile
import unittest
from pathlib import Path

import guard

NOW = 1797356000  # 4.3 days after the first post-patch sale on record (DATA_TS)


class FakeMW:
    def __init__(self, status=200, ok=True):
        self.calls, self.status, self.ok = [], status, ok

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if self.status != 200:
            return self.status, {"error": "nope"}
        return 200, {"ok": self.ok, "alert": {"id": int(path.split("/")[3]), **(body or {})}}


def sale(price, t=NOW - 3600):
    return {"t": t, "price": price, "qty": 1, "stats": {}, "slots": None, "owner": "x"}


class Guard(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.edits = self.d / "edits.jsonl"

    def paths(self):
        return {"mode_path": self.d / "mode", "caps_ok_path": self.d / "ok.json", "ceil_path": self.d / "c.json"}

    def test_mode_defaults_to_watch(self):
        p = self.d / "mode"
        self.assertEqual(guard.mode(p), "watch")
        p.write_text("garbage")
        self.assertEqual(guard.mode(p), "watch")
        p.write_text("live\n")
        self.assertEqual(guard.mode(p), "live")

    def test_ceiling_first_seen_then_follows_hand_change(self):
        c = guard.update_ceilings([{"id": 1, "max_price": 500000}], {}, {}, {})
        self.assertEqual(c["1"]["ceiling"], 500000)
        c = guard.update_ceilings([{"id": 1, "max_price": 450000}], c, {}, {"1": {"t": 0, "new": 400000}})
        self.assertEqual(c["1"]["ceiling"], 450000)
        c2 = guard.update_ceilings([{"id": 1, "max_price": 400000}], {"1": {"ceiling": 450000, "seen": 450000}}, {}, {"1": {"t": 0, "new": 400000}})
        self.assertEqual(c2["1"]["ceiling"], 450000)

    def test_label_ceiling_wins(self):
        c = guard.update_ceilings([{"id": 1, "max_price": 500000}], {}, {1: {"cap_ceiling": 300000}}, {})
        self.assertEqual(c["1"]["ceiling"], 300000)

    def test_edits_due_threshold_and_throttle(self):
        alerts = [{"id": 1, "max_price": 100000}]
        self.assertEqual(guard.edits_due({"1": {"cap": 98000}}, alerts, {}, NOW), [])
        self.assertEqual(guard.edits_due({"1": {"cap": 95000}}, alerts, {}, NOW), [{"id": 1, "old": 100000, "new": 95000}])
        self.assertEqual(guard.edits_due({"1": {"cap": 95000}}, alerts, {"1": {"t": NOW - 600, "new": 100000}}, NOW), [])

    def test_edits_capped_at_20(self):
        alerts = [{"id": i, "max_price": 100000} for i in range(30)]
        dec = {str(i): {"cap": 90000 - i * 100} for i in range(30)}
        due = guard.edits_due(dec, alerts, {}, NOW)
        self.assertEqual(len(due), 20)
        self.assertEqual(due[0]["id"], 29)

    def test_failed_patch_not_logged(self):
        out = guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, FakeMW(status=500), self.edits)
        self.assertEqual(out, [])
        self.assertFalse(self.edits.exists() and self.edits.read_text().strip())
        out = guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, FakeMW(ok=False), self.edits)
        self.assertEqual(out, [])

    def test_rollback_restores_old(self):
        mw = FakeMW()
        guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, mw, self.edits)
        n = guard.rollback(NOW - 10, [{"id": 1, "max_price": 90000}], mw, self.edits, now=NOW + 5, **self.paths())
        self.assertEqual(n, 1)
        self.assertEqual(mw.calls[-1], ("PATCH", "/v1/alerts/1", {"max_price": 100000}))

    def test_rollback_skips_alerts_changed_since(self):
        mw = FakeMW()
        guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, mw, self.edits)
        n = guard.rollback(NOW - 10, [{"id": 1, "max_price": 120000}], mw, self.edits, now=NOW + 5, **self.paths())
        self.assertEqual(n, 0)
        self.assertEqual(len(mw.calls), 1)

    def test_watch_mode_makes_no_mw_calls(self):
        mw = FakeMW()
        alerts = [{"id": 1, "item_id": 5, "rules": None, "max_price": 400000}]
        out = guard.run(alerts, {"1": "Thing"}, {5: [sale(300000)] * 5}, [], {}, NOW, "watch", mw,
                        ceil_path=self.d / "c.json", edits_path=self.edits, guard_path=self.d / "g.json", caps_ok_path=self.d / "ok.json", lucky=set())
        self.assertEqual(mw.calls, [])
        g = json.loads((self.d / "g.json").read_text())
        self.assertEqual(g["mode"], "watch")
        self.assertEqual(g["alerts"]["1"]["cap"], 261000)
        self.assertEqual(out["edits"], 0)

    def test_live_mode_edits_and_marks_lucky(self):
        mw = FakeMW()
        alerts = [{"id": 1, "item_id": 5, "rules": None, "max_price": 400000}]
        guard.run(alerts, {"1": "Thing"}, {5: [sale(300000)] * 5}, [], {}, NOW, "live", mw,
                  ceil_path=self.d / "c.json", edits_path=self.edits, guard_path=self.d / "g.json", caps_ok_path=self.d / "ok.json", lucky={1})
        self.assertEqual(mw.calls, [("PATCH", "/v1/alerts/1", {"max_price": 261000})])
        self.assertEqual(json.loads((self.d / "ok.json").read_text())["ids"], [1])

    def test_plan_holds_alert_without_item_id(self):
        p = guard.plan([{"id": 1, "item_id": None, "rules": None, "max_price": 1}, {"id": 2, "item_id": 5, "rules": None, "max_price": 1}],
                       {}, [], {}, {}, {"1": {"ceiling": 1}, "2": {"ceiling": 1}}, NOW)
        self.assertEqual(p["1"]["hold"], "UNKNOWN: no item id")
        self.assertEqual(p["2"]["hold"], "UNKNOWN: alert has no item name")


    def test_hand_change_beats_label_ceiling(self):  # review C3
        c = guard.update_ceilings([{"id": 1, "max_price": 250000}], {}, {1: {"cap_ceiling": 250000}}, {})
        c = guard.update_ceilings([{"id": 1, "max_price": 150000}], c, {1: {"cap_ceiling": 250000}}, {})
        self.assertEqual(c["1"]["ceiling"], 150000)

    def test_label_ceiling_never_above_live_limit(self):
        c = guard.update_ceilings([{"id": 1, "max_price": 200000}], {}, {1: {"cap_ceiling": 250000}}, {})
        self.assertEqual(c["1"]["ceiling"], 200000)

    def test_live_run_on_stale_alert_list_makes_no_edits(self):  # review I4
        mw = FakeMW()
        alerts = [{"id": 1, "item_id": 5, "rules": None, "max_price": 400000}]
        guard.run(alerts, {"1": "Thing"}, {5: [sale(300000)] * 5}, [], {}, NOW, "live", mw, alerts_at=NOW - 600,
                  ceil_path=self.d / "c.json", edits_path=self.edits, guard_path=self.d / "g.json", caps_ok_path=self.d / "ok.json", lucky=set())
        self.assertEqual(mw.calls, [])

    def test_mw_exception_stops_edits_without_logging(self):
        def boom(*a, **k):
            raise RuntimeError("API pool low")
        self.assertEqual(guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, boom, self.edits), [])
        self.assertFalse(self.edits.exists())

    def test_rollback_sets_watch_and_clears_caps_ok(self):  # review I5, I6
        mw, mode, ok, ceil = FakeMW(), self.d / "mode", self.d / "ok.json", self.d / "c.json"
        mode.write_text("live"); ok.write_text(json.dumps({"ids": [1, 2]})); ceil.write_text(json.dumps({"1": {"ceiling": 400000, "seen": 400000}}))
        guard.apply_edits([{"id": 1, "old": 100000, "new": 90000}], NOW, mw, self.edits)
        guard.rollback(NOW - 10, [{"id": 1, "max_price": 90000}], mw, self.edits, now=NOW + 5, mode_path=mode, caps_ok_path=ok, ceil_path=ceil)
        self.assertEqual(mode.read_text().strip(), "watch")
        self.assertEqual(json.loads(ok.read_text())["ids"], [2])
        self.assertEqual(json.loads(ceil.read_text())["1"], {"ceiling": 100000, "seen": 100000})


class Replay(unittest.TestCase):
    def rows(self, n, price=220000):
        return [{"line": i, "date": "2026-11-30", "item": "Sai", "note": f"67 att, 7 slots; bought ~22:{10 * i:02d}", "qty": 1,
                 "buy": price, "status": "sold", "tag": "flip", "alert_id": None, "sale_date": "2026-12-04 08:43"} for i in range(n)]

    def test_replay_stops_when_stock_builds(self):
        from guard_hold import buy_time
        t1 = buy_time("2026-11-30", "bought ~22:00")
        sales = [{"t": t1 - 86400 * k - 60, "price": 250000, "qty": 1, "stats": {"watk": 67, "slots": 7}, "slots": 7, "owner": "x"} for k in range(7)]
        out = guard.replay("Sai", {"watk": {"min": 67}, "slots": {"min": 7}}, t1 - 3600, t1 + 86400, sales, self.rows(6))
        self.assertEqual(len(out), 6)
        self.assertTrue(any(r["stopped"] for r in out[:5]))
        self.assertEqual(out[0]["paid"], 220000)

    def test_replay_uses_only_sales_before_each_buy(self):
        from guard_hold import buy_time
        t1 = buy_time("2026-11-30", "bought ~22:00")
        sales = [{"t": t1 - 3600, "price": 250000, "qty": 1, "stats": {"watk": 67, "slots": 7}, "slots": 7, "owner": "x"},
                 {"t": t1 + 1, "price": 250000, "qty": 1, "stats": {"watk": 67, "slots": 7}, "slots": 7, "owner": "x"}]
        out = guard.replay("Sai", {"watk": {"min": 67}, "slots": {"min": 7}}, t1 - 3600, t1 + 86400, sales, self.rows(2))
        self.assertEqual(out[0]["n7"], 1)
        self.assertEqual(out[1]["n7"], 2)


    def test_replay_ceiling_clamp_is_not_a_stop(self):
        from guard_hold import buy_time
        t1 = buy_time("2026-11-30", "bought ~22:00")
        sales = [{"t": t1 - 86400 * k - 60, "price": 400000, "qty": 1, "stats": {"watk": 67, "slots": 7}, "slots": 7, "owner": "x"} for k in range(7)]
        rows = self.rows(1, price=245999)
        out = guard.replay("Sai", {"watk": {"min": 67}, "slots": {"min": 7}}, t1 - 3600, t1 + 86400, sales, rows)
        self.assertEqual(out[0]["cap"], 245000)
        self.assertFalse(out[0]["stopped"])


if __name__ == "__main__":
    unittest.main()
