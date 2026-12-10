import unittest

from guard_price import comparable, decide, matches

NOW = 1797000000
WEEK = NOW - 7 * 86400


def S(price, t=NOW - 3600, qty=1, stats=None, slots=None, owner="x"):
    return {"t": t, "price": price, "qty": qty, "stats": stats or {}, "slots": slots, "owner": owner}


class Pricing(unittest.TestCase):
    def test_base_limit(self):
        d = decide([S(300000)] * 5, 0, 400000, NOW, WEEK)
        self.assertEqual(d["cap"], 261000)
        self.assertIsNone(d["hold"])

    def test_cut_as_stock_grows(self):  # 7 sales in 7 days = 1.0/day; held 1 -> days 1.0
        d = decide([S(300000)] * 7, 1, 400000, NOW, WEEK)
        self.assertEqual(d["cap"], 228000)

    def test_pause_at_two_days(self):
        d = decide([S(300000)] * 7, 2, 400000, NOW, WEEK)
        self.assertIsNone(d["cap"])
        self.assertEqual(d["hold"], "holding 2 unsold, market sells ~1.0/day: paused until stock is under 2 days")

    def test_evidence_floor(self):
        self.assertEqual(decide([S(300000)] * 4, 0, 400000, NOW, WEEK)["hold"], "UNKNOWN: 4 comparable post-patch sales (< 5)")

    def test_ceiling_clamp(self):
        self.assertEqual(decide([S(300000)] * 5, 0, 200000, NOW, WEEK)["cap"], 200000)

    def test_half_ceiling_hold(self):
        self.assertEqual(decide([S(300000)] * 5, 0, 600000, NOW, WEEK)["hold"], "market fell below half the original limit")

    def test_margin_floor_20k(self):  # 97,000 - 20,000; ceiling 150,000 keeps it above half
        self.assertEqual(decide([S(100000)] * 5, 0, 150000, NOW, WEEK)["cap"], 77000)

    def test_rate_window_at_least_one_day(self):
        self.assertAlmostEqual(decide([S(300000)] * 5, 0, 400000, NOW, NOW - 3600)["rate"], 5.0)

    def test_matches_rules(self):
        self.assertTrue(matches({"watk": 67, "slots": 7}, 7, {"watk": {"min": 67}, "slots": {"min": 7}}))
        self.assertFalse(matches({"watk": 66}, 7, {"watk": {"min": 67}}))
        self.assertFalse(matches({}, None, {"luk": {"min": 4}}))
        self.assertTrue(matches({}, 5, {"slots": {"min": 5, "max": 5}}))

    def test_outliers_dropped(self):
        out = comparable([S(300000)] * 5 + [S(1999999), S(40000)], None)
        self.assertEqual(sorted(x["price"] for x in out), [300000] * 5)


if __name__ == "__main__":
    unittest.main()
