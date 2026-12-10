import unittest

from guard_hold import buy_time, held_at, held_units, parse_note

SAI = {"id": 900, "item_id": 1332000, "rules": {"watk": {"min": 67}, "slots": {"min": 7}}}
T0 = buy_time("2026-11-30", "bought ~20:00")


def R(note="67 att, 7 slots; bought ~23:27", qty=1, status="held", alert_id=None, item="Sai", date="2026-11-30", sale_date=None, line=1):
    return {"line": line, "date": date, "item": item, "note": note, "qty": qty, "status": status, "tag": "flip",
            "alert_id": alert_id, "sale_date": sale_date}


def SS(t, stats=None):
    return {"t": t, "price": 150000, "qty": 1, "stats": stats if stats is not None else {"watk": 67, "slots": 7}, "slots": 7, "owner": "Aramo"}


class Holdings(unittest.TestCase):
    def test_parse_note(self):
        self.assertEqual(parse_note("67 att, 7 slots; bought ~23:27"), {"watk": 67, "slots": 7})
        self.assertEqual(parse_note("bought ~23:27"), {})

    def test_buy_time_cet(self):
        self.assertEqual(buy_time("2026-11-30", "67 att; bought ~23:27"), 1796077620)

    def test_match_by_alert_id(self):
        self.assertEqual(held_units(SAI, "Sai", [R(item="Something else", note="", alert_id=900)], [], T0), 1)

    def test_match_by_name_and_note(self):
        self.assertEqual(held_units(SAI, "Sai", [R(line=i) for i in range(3)], [], T0), 3)

    def test_note_failing_rules_excluded(self):
        self.assertEqual(held_units(SAI, "Sai", [R(note="60 att, 7 slots")], [], T0), 0)

    def test_unplaceable_counts(self):
        self.assertEqual(held_units(SAI, "Sai", [R(note="bought ~23:27")], [], T0), 1)

    def test_units_use_qty(self):
        self.assertEqual(held_units(SAI, "Sai", [R(qty=4)], [], T0), 4)

    def test_unlogged_shop_sale_subtracts(self):
        rows = [R(line=i) for i in range(3)]
        self.assertEqual(held_units(SAI, "Sai", rows, [SS(1796200000)], T0), 2)

    def test_logged_sale_not_double_counted(self):
        rows = [R(line=1), R(line=2), R(line=3, status="sold", sale_date="2026-12-03 21:10")]
        self.assertEqual(held_units(SAI, "Sai", rows, [SS(1796330000)], T0), 2)

    def test_no_alert_name_matches_only_by_id(self):
        rows = [R(line=1), R(line=2, alert_id=900, item="x", note="")]
        self.assertEqual(held_units(SAI, None, rows, [], T0), 1)

    def test_held_at_replay(self):
        rows = [R(line=1, note="67 att, 7 slots; bought ~23:00", status="sold", sale_date="2026-12-03 21:10"),
                R(line=2, note="67 att, 7 slots; bought ~23:10", status="sold", sale_date="2026-12-03 21:10"),
                R(line=3, note="67 att, 7 slots; bought ~23:20", status="sold", sale_date="2026-12-03 21:10")]
        t3 = buy_time("2026-11-30", "bought ~23:20")
        t4 = buy_time("2026-12-03", "bought ~21:10")
        self.assertEqual(held_at(rows, t3 + 60, "Sai", SAI["rules"]), 3)
        self.assertEqual(held_at(rows, t4 + 60, "Sai", SAI["rules"]), 0)


if __name__ == "__main__":
    unittest.main()
