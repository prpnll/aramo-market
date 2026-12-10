import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import switch

NOW = 1797000000
ALERTS = [{"id": 1, "item_id": 10, "max_price": 5000}, {"id": 2, "item_id": 20, "max_price": 5000}]
OFF_HOLD = {"active": False}


class SwitchGuard(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.g, self.m = self.d / "guard.json", self.d / "mode"
        p = mock.patch.object(switch, "item_sales_24h", return_value={10: 0, 20: 5})
        p.start(); self.addCleanup(p.stop)
        p2 = mock.patch.object(switch, "jload", side_effect=lambda path, default=None: default)  # no lucky / caps_ok files
        p2.start(); self.addCleanup(p2.stop)

    def guard(self, mode="live", at=NOW - 60, alerts=None):
        self.g.write_text(json.dumps({"at": at, "mode": mode, "alerts": alerts or {}}))

    def view(self):
        return switch.guard_view(NOW, self.g, self.m)

    def test_watch_mode_unchanged(self):
        self.m.write_text("watch")
        self.guard(alerts={"1": {"cap": 1000, "hold": None}})
        self.assertIsNone(self.view())
        self.assertEqual(switch.policy(ALERTS, OFF_HOLD, self.view()), switch.policy(ALERTS, OFF_HOLD))

    def test_live_stale_holds_all(self):
        self.m.write_text("live")
        self.guard(at=NOW - 1000)
        want, held = switch.policy(ALERTS, OFF_HOLD, self.view())
        self.assertEqual(want, set())
        self.assertEqual({h["reason"] for h in held}, {"guard not reporting"})

    def test_live_missing_guard_holds_all(self):
        self.m.write_text("live")
        want, held = switch.policy(ALERTS, OFF_HOLD, self.view())
        self.assertEqual((want, len(held)), (set(), 2))

    def test_live_ignores_watch_written_guard_json(self):
        self.m.write_text("live")
        self.guard(mode="watch", alerts={"1": {"cap": 1000, "hold": None}, "2": {"cap": 1000, "hold": None}})
        want, held = switch.policy(ALERTS, OFF_HOLD, self.view())
        self.assertEqual(want, set())
        self.assertEqual({h["reason"] for h in held}, {"guard not reporting"})

    def test_live_guard_hold_reason_passed(self):
        self.m.write_text("live")
        self.guard(alerts={"1": {"cap": None, "hold": "market falling ~9%/day"}, "2": {"cap": 5000, "hold": None}})
        want, held = switch.policy(ALERTS, OFF_HOLD, self.view())
        self.assertEqual(want, {2})
        self.assertEqual(held, [{"id": "1", "reason": "market falling ~9%/day"}])

    def test_live_guard_ok_skips_thin_rule(self):
        self.m.write_text("live")
        self.guard(alerts={"1": {"cap": 5000, "hold": None}})  # item 10 has 0 sales in 24h; alert 2 not listed -> old rules
        want, held = switch.policy(ALERTS, OFF_HOLD, self.view())
        self.assertEqual(want, {1, 2})

    def test_global_hold_still_wins(self):
        self.m.write_text("live")
        self.guard(alerts={"1": {"cap": 5000, "hold": None}, "2": {"cap": 5000, "hold": None}})
        want, _ = switch.policy(ALERTS, {"active": True, "auto": ["no post-patch data"]}, self.view())
        self.assertEqual(want, set())


    def test_live_holds_until_guard_limit_applied(self):  # review C2
        self.m.write_text("live")
        alerts = [{"id": 1, "item_id": 10, "max_price": 400000}]
        self.guard(alerts={"1": {"cap": 261000, "hold": None}})
        want, held = switch.policy(alerts, OFF_HOLD, self.view())
        self.assertEqual(want, set())
        self.assertEqual(held, [{"id": "1", "reason": "guard limit 261,000 not applied yet"}])


if __name__ == "__main__":
    unittest.main()
