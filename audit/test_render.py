import unittest

from audit.render import render_markdown, render_html


def row(i, verdict, theme="alerts", quote="q", drift=None, conflicts=(), doc="transcript"):
    return {"id": f"S00{i}", "quote": quote, "theme": theme,
            "sources": [{"doc": doc, "locator": "L1"}],
            "conflicts_with": list(conflicts), "drift": drift,
            "today": "t", "verdict": verdict,
            "evidence": [{"ref": "snapshot/ops.txt", "checked_at": "2026-12-10T20:52Z"}],
            "where_looked": "w" if verdict == "UNKNOWN" else ""}


ROWS = [row(1, "met"), row(2, "partly", theme="site"), row(3, "UNKNOWN")]
T = "2026-12-10 20:48-20:56 UTC"


class Markdown(unittest.TestCase):
    def test_md_counts(self):
        self.assertIn("met 1 · partly 1 · not yet 0 · UNKNOWN 1", render_markdown(ROWS, T))

    def test_md_groups_by_theme(self):
        md = render_markdown(ROWS, T)
        self.assertEqual(md.count("## alerts"), 1)
        self.assertEqual(md.count("## site"), 1)
        self.assertNotIn("## ledger", md)


class Html(unittest.TestCase):
    def test_html_escapes(self):
        h = render_html([row(1, "met", quote='a <b> & "c"')], T)
        self.assertIn("a &lt;b&gt; &amp; &quot;c&quot;", h)
        self.assertNotIn("a <b>", h)

    def test_html_filter_attrs(self):
        h = render_html(ROWS, T)
        self.assertIn('data-verdict="partly"', h)
        self.assertIn('data-theme="site"', h)
        self.assertIn('data-source="transcript"', h)


class Both(unittest.TestCase):
    def test_drift_marked(self):
        r = [row(1, "met", drift={"summary_doc": "goals.md", "what_changed": "dropped"})]
        self.assertIn("drift:", render_markdown(r, T))
        self.assertIn("drift:", render_html(r, T))

    def test_conflict_links(self):
        r = [row(1, "met", conflicts=["S002"]), row(2, "partly", conflicts=["S001"])]
        self.assertIn('href="#S002"', render_html(r, T))
        self.assertIn("(#S002)", render_markdown(r, T))


if __name__ == "__main__":
    unittest.main()


class MarkdownSafety(unittest.TestCase):
    def test_md_escapes_quote_markup(self):
        md = render_markdown([row(1, "met", quote="a *b* _c_")], T)
        self.assertIn(r"a \*b\* \_c\_", md)

    def test_md_has_row_anchors(self):
        self.assertIn('<a id="S001"></a>', render_markdown(ROWS, T))
