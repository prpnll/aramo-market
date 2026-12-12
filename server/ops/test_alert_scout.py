import unittest
import alert_scout as A, flip_scout as F, sale_stats as SS, guard

NOW = 1797100000
def s(p, tts=900, ago=3600, shop=None, **st): return {"t": NOW - ago, "price": p, "qty": 1, "stats": st, "slots": st.get("slots"), "owner": "o", "shop": shop, "tts": tts}
def market(low=1, tts=900): return [s(1_000_000, shop=i, ago=3000 * i + 60, slots=5, crit_rate=2) for i in range(16)] + [s(700_000, tts, 5000 + i, 50 + i, slots=5, crit_rate=2) for i in range(2 * low)]
R = {"crit_rate": {"min": 2, "max": 2}, "slots": {"min": 5, "max": 5}}
C = {"item_id": 7, "name": "X", "rules": R, "cap": 800000, "score": 5, "rate": 9, "ref": 10, "deals": 2, "gain": 3, "low": 4}


class Judge(unittest.TestCase):
    j = staticmethod(lambda m: F.judge(m, NOW, NOW - F.WINDOW, 3_000_000))
    def test_good(self): d = self.j(market()); self.assertTrue(700_000 <= d["cap"] < 900_000); self.assertGreater(d["gain"], 25000)
    def test_sniped_deals_do_not_count(self): self.assertIsNone(self.j(market(tts=20))); self.assertIsNone(self.j(market(tts=None)))
    def test_one_shop_cannot_make_a_market(self): self.assertIsNone(self.j([{**x, "shop": 1} for x in market()]))
    def test_few_sales(self): self.assertIsNone(self.j(market()[:9]))
    def test_nx_is_out(self): self.assertFalse(F.flippable(1107063, {1082000})); self.assertTrue(F.flippable(1082000, {1082000})); self.assertTrue(F.flippable(2040804, set()))


class Nx(unittest.TestCase):
    def test_only_tradable_crate_clothes(self):
        import json
        from pathlib import Path
        doc = json.loads(Path(A.NX_LIST).read_text())
        it = [(1, "Man's Shirts", "nx_equips", 1), (2, "Moon and Sun Cape", "nx_equips", 1), (3, "White Choco Bunny", "nx_equips", 1), (4, "Red Ribbon", "pet_equips", 1),
              (5, "Red Loose Sox", "nx_equips", 1), (6, "Mystery Hair Coupon", "beauty", 0), (7, "SP Reset Scroll", "other_cash", 0), (8, "Brand New Crate Hat", "nx_equips", 1), (9, "Man's Shirts", None, None)]
        self.assertEqual(F.resellable_nx(it, doc), {1, 2}); self.assertEqual(F.resellable_nx(it, {}), set())


class NxBar(unittest.TestCase):
    def test_price_must_hold_and_pay_ten_percent(self):
        m = lambda new, old: [s(new, ago=3600) for _ in range(5)] + [s(old, ago=30 * 3600) for _ in range(5)]; good = {"gain": 20, "paid": 100}
        self.assertTrue(F.nx_ok(m(100, 100), good, NOW)); self.assertFalse(F.nx_ok(m(99, 100), good, NOW))
        self.assertFalse(F.nx_ok(m(100, 100), {"gain": 9, "paid": 100}, NOW)); self.assertFalse(F.nx_ok(m(100, 100)[:5], good, NOW))


class Rules(unittest.TestCase):
    def test_pins_what_varies(self):
        m = F.markets([s(1, slots=5, wdef=6, crit_rate=2), s(1, slots=5, wdef=6), s(1, slots=4, wdef=6, crit_rate=2)])
        self.assertIn({"slots": {"min": 5, "max": 5}, "crit_rate": {"max": 0}}, [r for r, _ in m]); self.assertEqual(len(m), 3)
    def test_scroll_has_no_rules(self): self.assertEqual(F.markets([s(1), s(2)])[0][0], None)


class MissingCrit(unittest.TestCase):
    def test_dropped_only_when_item_always_had_it(self):
        need = SS.needed(1, [{}], {1: [100, 99, 0]}); self.assertEqual(need, ["crit_rate"])
        self.assertFalse(SS.complete({"slots": 5}, need)); self.assertEqual(SS.needed(2, [{"crit_rate": 1}], {2: [100, 5, 0]}), [])
        self.assertEqual(SS.needed(3, [{"crit_rate": 1}, {}], {}), ["crit_rate"])


class Step(unittest.TestCase):
    def go(self, st, fl, alerts=(), labels=None, t=NOW, pl=None, built=1, hand=()): return A.step(st, fl, pl or {}, built, list(alerts), labels or {}, set(hand), t)
    def test_needs_confirmation_and_no_gap(self):
        st = {}; self.assertEqual(self.go(st, {"k": C})[0], []); self.assertEqual(len(self.go(st, {"k": C}, t=NOW + 5400)[0]), 1)
        self.go(st, {}, t=NOW + 6000); self.assertEqual(self.go(st, {"k": C}, t=NOW + 9000)[0], [])
    def test_skips_covered_and_limits(self):
        st = {"seen": {"k": {"t": 0}}}; a = {"id": 1, "item_id": 7, "rules": {"crit_rate": {"min": 2}}}
        self.assertEqual(self.go(st, {"k": C}, [a])[0], [])
        full = [{"id": i, "item_id": 8, "rules": None} for i in range(90)]; self.assertEqual(self.go(st, {"k": C}, full)[0], [])
        many = {f"k{i}": {**C, "item_id": 100 + i} for i in range(9)}; self.assertEqual(len(self.go({"seen": {k: {"t": 0} for k in many}}, many)[0]), 4)
    def test_removes_only_its_own_after_three_days(self):
        al = [{"id": 1, "item_id": 7, "max_price": 5}, {"id": 2, "item_id": 7, "max_price": 5}, {"id": 3, "item_id": 7, "max_price": 5}]
        lab = {1: {"auto": True, "scout_key": "k", "name": "X"}, 2: {"name": "Ryan's"}, 3: {"auto": True, "scout_key": "z"}}; st = {}
        self.assertEqual(self.go(st, {}, al, lab, hand=["3"])[1], []); self.assertEqual(self.go(st, {}, al, lab, NOW + 2 * 86400, hand=["3"])[1], [])
        self.assertEqual([r["id"] for r in self.go(st, {}, al, lab, NOW + 4 * 86400, hand=["3"])[1]], [1])
    def test_play_waits_for_second_rebuild(self):
        p = {"item_id": 7, "stat": "W.ATK", "start_roll": 3, "slots": 7}; pl = {"p": {"item_id": 7, "name": "X", "rules": {}, "cap": 1, "play": p}}; st = {}
        self.assertEqual(self.go(st, {}, pl=pl)[0], []); self.assertEqual(self.go(st, {}, pl=pl, t=NOW + 9000)[0], []); self.assertEqual(len(self.go(st, {}, pl=pl, built=2)[0]), 1)


class Create(unittest.TestCase):
    def test_deletes_when_it_cannot_switch_off(self):
        calls = []
        def mw(m, p, b=None): calls.append((m, p)); return (201, {"ok": True, "alert": {"id": 9}}) if p == "/v1/alerts" else (500, {})
        self.assertIsNone(A.create({**C, "key": "k"}, NOW, mw)); self.assertEqual(calls[-1], ("DELETE", "/v1/alerts/9"))


class GuardAuto(unittest.TestCase):
    def test_auto_flip_follows_market_up_but_hand_limit_stays(self):
        sales = {7: market()}; a = [{"id": 1, "item_id": 7, "max_price": 300000, "rules": R}]; lab = {1: {"auto": True, "cap_max": 3_000_000}}
        run = lambda c: guard.plan(a, sales, [], {}, {"1": "X"}, {"1": c}, NOW, lab)["1"]["cap"]
        self.assertGreater(run({"ceiling": 300000}), 700000); self.assertEqual(run({"ceiling": 300000, "hand": True}), 300000)


if __name__ == "__main__":
    unittest.main()
