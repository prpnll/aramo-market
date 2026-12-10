"""Regression tests for the final review's findings on audit/rows.json."""
import json
import os
import unittest

ROWS = {r["id"]: r for r in json.load(open(os.path.join(os.path.dirname(__file__), "rows.json"), encoding="utf-8"))}


class ReviewFindings(unittest.TestCase):
    def test_overstated_met_rows_downgraded(self):
        for i in ["S042", "S059", "S078", "S081", "S035", "S019", "S103", "S084"]:
            self.assertNotEqual(ROWS[i]["verdict"], "met", i)

    def test_small_return_on_big_money_is_not_yet(self):
        self.assertEqual(ROWS["S079"]["verdict"], "not yet")

    def test_assistant_words_attributed(self):
        for i, loc in [("S016", "L256-260"), ("S017", "L267-268"), ("S091", "L258-259"), ("S093", "L263-265"), ("S001", "L286")]:
            locs = [s["locator"] for s in ROWS[i]["sources"] if s["doc"] == "transcript"]
            self.assertTrue(locs and all("assistant" in l for l in locs if loc in l), (i, locs))

    def test_missing_intents_added(self):
        quotes = " ".join(r["quote"] for r in ROWS.values())
        for frag in ["fair chance in any competition", "it shouldn't wait", "not independent confirmation",
                     "time and coordination", "listing price and supporting evidence"]:
            self.assertIn(frag, quotes)

    def test_ledger_mismatch_named(self):
        self.assertIn("127", ROWS["S091"]["today"])
        self.assertIn("583", ROWS["S091"]["today"])

    def test_reserve_drift_flagged(self):
        self.assertIsNotNone(ROWS["S085"]["drift"])


if __name__ == "__main__":
    unittest.main()
