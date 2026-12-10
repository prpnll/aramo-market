import os
import tempfile
import unittest

from audit.audit_rows import validate_row, validate_all


def base(**kw):
    r = {"id": "S001", "quote": "alerts stay off when I'm not shopping",
         "sources": [{"doc": "transcript", "locator": "L10"}],
         "theme": "alerts", "conflicts_with": [], "drift": None}
    r.update(kw)
    return r


def final(**kw):
    r = base(today="Switch reacts within 10 s.", verdict="partly",
             evidence=[{"ref": "snapshot/ops.txt", "checked_at": "2026-12-10T16:00Z"}],
             where_looked="")
    r.update(kw)
    return r


class ValidateRow(unittest.TestCase):
    def test_extract_ok(self):
        self.assertEqual(validate_row(base(), "extract"), [])

    def test_bad_theme(self):
        errs = validate_row(base(theme="misc"), "extract")
        self.assertEqual(len(errs), 1)
        self.assertIn("theme", errs[0])

    def test_final_needs_verdict(self):
        errs = validate_row(final(verdict=""), "final")
        self.assertTrue(any("verdict" in e for e in errs))

    def test_unknown_needs_where_looked(self):
        errs = validate_row(final(verdict="UNKNOWN", where_looked=""), "final")
        self.assertTrue(any("where_looked" in e for e in errs))

    def test_met_needs_snapshot_evidence(self):
        errs = validate_row(final(verdict="met", evidence=[
            {"ref": "systems.md", "checked_at": "2026-12-10T16:00Z"}]), "final")
        self.assertTrue(any("snapshot" in e for e in errs))

    def test_met_with_snapshot(self):
        self.assertEqual(validate_row(final(verdict="met"), "final"), [])

    def test_rejects_secret_like(self):
        tok = "ab12" * 10
        errs = validate_row(final(today="token " + tok), "final")
        self.assertTrue(any("secret" in e for e in errs))


class ValidateAll(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        open(os.path.join(self.tmp, "ops.txt"), "w").write("checked_at: x\n")

    def test_conflict_ids_exist(self):
        errs = validate_all([final(conflicts_with=["S999"])], "final", self.tmp)
        self.assertTrue(any("S999" in e for e in errs))

    def test_snapshot_ref_exists(self):
        r = final(evidence=[{"ref": "snapshot/missing.txt", "checked_at": "t"}])
        errs = validate_all([r], "final", self.tmp)
        self.assertTrue(any("missing.txt" in e for e in errs))

    def test_valid_set_passes(self):
        self.assertEqual(validate_all([final()], "final", self.tmp), [])


if __name__ == "__main__":
    unittest.main()


class SnapshotScan(unittest.TestCase):
    def test_snapshot_secret_like_flagged(self):
        from audit.audit_rows import scan_snapshot
        d = tempfile.mkdtemp()
        open(os.path.join(d, "x.txt"), "w").write('checked_at: t\n{"nonce": "9f5fab49fc354d3b8ee30821"}\n')
        self.assertTrue(scan_snapshot(d))

    def test_snapshot_short_ids_ok(self):
        from audit.audit_rows import scan_snapshot
        d = tempfile.mkdtemp()
        open(os.path.join(d, "x.txt"), "w").write("checked_at: t\ncf-ray: a67f20706be8f871-MAD version c700905d\n")
        self.assertEqual(scan_snapshot(d), [])
