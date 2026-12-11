import unittest

from guard_price import comparable, decide, matches, price_rules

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


    def test_comparable_is_fast_on_big_markets(self):
        import time
        sales = [S(300000 + (i % 50) * 1000) for i in range(10000)] + [S(5000000)]
        t = time.time()
        out = comparable(sales, None)
        self.assertLess(time.time() - t, 0.5)
        self.assertEqual(len(out), 10000)


class Trend(unittest.TestCase):
    def test_price_rules_band_min(self):
        self.assertEqual(price_rules({"watk": {"min": 67}, "slots": {"min": 7}}), {"watk": {"min": 67, "max": 67}, "slots": {"min": 7, "max": 7}})
        self.assertEqual(price_rules({"luk": {"min": 4, "max": 6}}), {"luk": {"min": 4, "max": 6}})
        self.assertIsNone(price_rules(None))

    def test_falling_market_holds(self):
        sales = [S(330000, t=NOW - 3 * 86400)] * 5 + [S(240000, t=NOW - 12 * 3600)] * 5
        d = decide(sales, 0, 400000, NOW, WEEK)
        self.assertIsNone(d["cap"])
        self.assertTrue(d["hold"].startswith("market falling ~"), d["hold"])

    def test_slow_fall_lowers_limit(self):
        sales = [S(306000, t=NOW - 3 * 86400)] * 5 + [S(300000, t=NOW - 6 * 3600)] * 5
        d = decide(sales, 0, 400000, NOW, WEEK)
        self.assertIsNone(d["hold"])
        self.assertLess(d["cap"], 261000)

    def test_rise_not_counted(self):
        sales = [S(200000, t=NOW - 3 * 86400)] * 5 + [S(300000, t=NOW - 6 * 3600)] * 5
        self.assertEqual(decide(sales, 0, 400000, NOW, WEEK)["cap"], 261000)


    def test_short_window_prices_with_assumed_fall(self):  # Ryan Dec 11: manage alerts now; before 3 days assume a 3%/day fall
        d = decide([S(300000, t=NOW - 3600 * k) for k in range(1, 8)], 0, 400000, NOW, NOW - 2 * 86400)
        self.assertIsNone(d["hold"])
        self.assertEqual(d["cap"], 257000)  # 300k * 0.97^0.5 resell days, less 3% fee and 10% margin
        self.assertEqual(d["drop"], 0.03)
        self.assertTrue(d["assumed"])

if __name__ == "__main__":
    unittest.main()
