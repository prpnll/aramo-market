import json, tempfile, unittest
from pathlib import Path

import alert_changes as AC
import guard, sync, watcher
from guard_price import decide_play, matches

NOW = 1_800_000_000
HIT = {"cap": 228000, "hold": None, "n7": 40, "rate": 12.0, "median": 280000, "ref": 280000, "held": 0, "ceiling": 300000, "drop": 0.03, "assumed": True, "name": "Sai"}


class Reasons(unittest.TestCase):
    def test_cap_reason_is_plain(self):
        w = AC.cap_why(HIT)
        self.assertIn("280,000", w); self.assertIn("3% a day", w); self.assertNotIn("hold ", w)
        self.assertIn("you hold 2 unsold", AC.cap_why({**HIT, "held": 2}))
        self.assertIn("original limit of 228,500", AC.cap_why({**HIT, "ceiling": 228500}))

    def test_pause_and_clear_logged_once(self):
        held = {**HIT, "cap": None, "hold": "UNKNOWN: 4 comparable post-patch sales (< 5)"}
        self.assertEqual(AC.decisions({"1": HIT}, {"1": held}, NOW)[0]["kind"], "paused")
        self.assertEqual(AC.decisions({"1": held}, {"1": {**held, "hold": "UNKNOWN: 3 comparable post-patch sales (< 5)"}}, NOW), [])
        c = AC.decisions({"1": held}, {"1": HIT}, NOW)[0]
        self.assertEqual((c["kind"], c["new"]), ("cleared", 228000))
        self.assertEqual(AC.decisions({}, {"1": held}, NOW), [])

    def test_outside_changes(self):
        names = {"1": "Sai", "2": "Cromi"}
        r, snap = AC.outside({}, [{"id": 1, "max_price": 5}], names, {}, NOW)
        self.assertEqual(r, [])
        r, _ = AC.outside(snap, [{"id": 1, "max_price": 9}, {"id": 2, "max_price": 3}], names, {}, NOW)
        self.assertEqual(sorted(x["kind"] for x in r), ["added", "cap"])
        self.assertEqual(AC.outside(snap, [{"id": 1, "max_price": 9}], names, {"1": {"t": 1, "new": 9}}, NOW)[0], [])
        self.assertEqual(AC.outside(snap, [], names, {}, NOW)[0][0]["kind"], "removed")

    def test_switch_changes(self):
        st = {"state": "off", "hold": False}
        self.assertEqual(AC.switch_changes({}, "on", {"active": True}, NOW), [])
        r = AC.switch_changes(st, "on", {"active": True, "auto": ["newest listing is 16 min old"]}, NOW)
        self.assertEqual([x["kind"] for x in r], ["switch_on", "hold_on"]); self.assertIn("16 min", r[1]["why"])
        self.assertEqual(AC.switch_changes(st, "off", {"active": False}, NOW), [])

    def test_latest_newest_first_and_bad_lines(self):
        p = Path(tempfile.mkdtemp()) / "c.jsonl"
        AC.add([AC.rec(1, "cap", "a"), AC.rec(3, "cap", "b")], p); p.open("a").write("{bad\n")
        self.assertEqual([x["t"] for x in AC.latest(1, p)], [3])
        self.assertEqual(AC.latest(5, p.parent / "none"), [])


class GuardLogs(unittest.TestCase):
    def test_live_edit_is_logged_with_reason_and_not_as_outside(self):
        d = Path(tempfile.mkdtemp()); now = guard.PATCH_TS + 2 * 86400
        al = [{"id": 1, "item_id": 5, "max_price": 300000, "rules": None}]
        sales = {5: [{"t": now - 600 * i, "price": 250000, "qty": 1, "stats": {}, "slots": None, "owner": "x"} for i in range(1, 30)]}
        def mw(m, path, body):
            al[0]["max_price"] = body["max_price"]; return 200, {"ok": True, "alert": {}}
        kw = dict(ceil_path=d / "ceil.json", edits_path=d / "e.jsonl", guard_path=d / "guard.json", caps_ok_path=d / "ok.json")
        for t in (now, now + 300):
            guard.run(al, {"1": "X"}, sales, [], {}, t, "live", mw, **kw)
        c = AC.latest(9, d / "alert_changes.jsonl")
        self.assertEqual([(x["kind"], x["old"], x["by"]) for x in c], [("cap", 300000, "guard")])
        self.assertIn("250,000", c[0]["why"])
        al[0]["max_price"] = 200000
        guard.run(al, {"1": "X"}, sales, [], {}, now + 600, "live", mw, **kw)
        self.assertEqual(AC.latest(1, d / "alert_changes.jsonl")[0]["by"], "other")


class Feed(unittest.TestCase):
    def test_outage_and_return(self):
        st = {"streak": 9, "back_at": 5}
        self.assertEqual(watcher.feed_step(st, 0, NOW - 1000, NOW, True), [])
        n = watcher.feed_step(st, 0, NOW - 1900, NOW, True)
        self.assertEqual(n[0][0], f"data-stalled-{NOW}")
        self.assertEqual(watcher.feed_step(st, 0, NOW - 2200, NOW + 300, True), [])
        got = [watcher.feed_step(st, 50, NOW + 600 + 300 * i, NOW + 600 + 300 * i, False) for i in range(4)]
        self.assertEqual([len(x) for x in got], [0, 0, 1, 0])
        self.assertEqual(got[2][0][0], f"data-back-{NOW}"); self.assertNotIn("stalled_at", st)

    def test_outage_is_silent_while_off(self):
        st = {"streak": 9, "back_at": 5}
        self.assertEqual(watcher.feed_step(st, 0, NOW - 1900, NOW, False), []); self.assertEqual(st["stalled_at"], NOW)


class Plays(unittest.TestCase):
    def test_match_needs_exact_copy(self):
        p = [{"item_id": 7, "stat": "W.DEF", "start_roll": 46, "slots": 7, "label": "RECOMMEND", "max_buy": 9}]
        f = lambda rules, i=7: sync.play_for({"item_id": i, "rules": rules}, p)
        s7 = {"min": 7, "max": 7}
        self.assertEqual(f({"wdef": {"min": 46, "max": 46}, "slots": s7})["label"], "RECOMMEND")
        self.assertIsNone(f({"wdef": {"min": 47}, "slots": s7})); self.assertIsNone(f(None)); self.assertIsNone(f({"luk": {"min": 1}, "slots": s7}))
        self.assertIsNone(f({"wdef": {"min": 46, "max": 46}, "slots": s7}, 8))


PLAY = {"item_id": 7, "stat": "M.ATK", "start_roll": 81, "label": "RECOMMEND", "basis": "post-patch", "buy": 999999, "cash": 1454992,
        "max_buy": 1377229, "path": "7 Lesser, then sell", "end": {"per_wk": 16.2}}


class PlayLimits(unittest.TestCase):
    def d(self, held=0, hand=None, days=2.6, age=60, **kw):
        return decide_play({**PLAY, **kw}, NOW - age, days, held, hand, NOW)

    def test_limit_keeps_profit_at_the_low_price(self):
        d = self.d(); spend = 454993
        self.assertEqual(d["cap"], 1289000)
        low_net = PLAY["max_buy"] + spend
        self.assertGreaterEqual(low_net / (d["cap"] + spend), 1.05)
        self.assertIn("7 Lesser", AC.cap_why(d))

    def test_holds(self):
        for kw, word in (({"label": "GAMBLE"}, "not recommended"), ({"basis": "pre-patch"}, "not recommended"), ({"age": 90000}, "day old"),
                         ({"end": {"per_wk": 8.1}}, "only 3"), ({"held": 5}, "holding 5"), ({"max_buy": None}, "no profit"),
                         ({"buy": 48899, "cash": 2148899, "max_buy": 55556}, "too thin")):
            d = self.d(**kw); self.assertIsNone(d["cap"]); self.assertIn(word, d["hold"])
        self.assertIsNotNone(decide_play(None, NOW, 3, 0, None, NOW)["hold"])

    def test_stock_and_hand_limit_lower_it(self):
        self.assertLess(self.d(held=2)["cap"], self.d()["cap"]); self.assertEqual(self.d(hand=800000)["cap"], 800000)

    def test_guard_uses_the_play_for_a_labelled_alert(self):
        feed = {"built_at": NOW - 60, "window_utc": ["2026-12-09 15:01", "2026-12-12 05:57"], "plays": [PLAY]}
        a = [{"id": 1, "item_id": 7, "max_price": 900000, "rules": {"matk": {"min": 81, "max": 81}}}]
        ref = {1: {"play_ref": {"item_id": 7, "stat": "M.ATK", "start_roll": 81}}}
        run = lambda c: guard.plan(a, {}, [], {}, {"1": "Cromi"}, {"1": c}, NOW, ref, feed)["1"]["cap"]
        self.assertEqual(run({"ceiling": 900000, "seen": 900000}), 1289000)
        self.assertEqual(run({"ceiling": 900000, "seen": 900000, "hand": True}), 900000)


class MissingStat(unittest.TestCase):
    def test_missing_stat_counts_as_zero(self):
        r = {"wdef": {"min": 42, "max": 42}, "acc": {"max": 0}, "slots": {"min": 7, "max": 7}}
        self.assertTrue(matches({"wdef": 42, "slots": 7}, 7, r)); self.assertFalse(matches({"wdef": 42, "acc": 1, "slots": 7}, 7, r))
        self.assertFalse(matches({"slots": 7}, 7, {"watk": {"min": 5}})); self.assertFalse(matches({}, None, {"slots": {"max": 7}}))


if __name__ == "__main__":
    unittest.main()
