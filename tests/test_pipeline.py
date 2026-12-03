"""Run with: python3 -m unittest discover -s tests -v   (from the palm_pilot folder)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from palm.load import load_rows
from palm.checks import cross_check_first_print, shows_render_date_risk
from palm.baselines import days_scaled_projection, median_gap
from palm.evaluate import decompose, fingerprint

CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "pilot_rows.csv")


class TestChecks(unittest.TestCase):
    def test_star_september_typo_is_caught(self):
        ok, implied, gap = cross_check_first_print(1.22, 1.29, -12.13, tol=0.03)
        self.assertFalse(ok)
        self.assertAlmostEqual(implied, 1.1335, places=3)

    def test_mpoc_september_value_passes(self):
        ok, _, _ = cross_check_first_print(1.12, 1.29, -12.13, tol=0.03)
        self.assertTrue(ok)

    def test_edge_its_june_article_is_not_2026(self):
        # Article text: "June 30 ... said on Monday". 30 June 2026 is a Tuesday, so a 2026 page date cannot be right.
        import datetime
        self.assertTrue(shows_render_date_risk(datetime.date(2026, 7, 11), "Monday", 30, 6))
        self.assertFalse(shows_render_date_risk(datetime.date(2025, 7, 11), "Monday", 30, 6))


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.rows = load_rows(CSV)

    def test_days_scaling_may(self):
        may = [r for r in self.rows if r["month"] == "2026-05"][0]
        self.assertAlmostEqual(days_scaled_projection(may), 1264800.0)

    def test_identity_holds(self):
        for d in decompose(self.rows):
            self.assertAlmostEqual(d["Y_minus_P"], d["extrap_F_minus_P"] + d["scope_Y_minus_F"], places=6)

    def test_no_lookahead_in_gap_median(self):
        # Median gap computed before row 3 must not use rows 3 onward.
        g_before = median_gap(self.rows, 6, upto=5)
        changed = [dict(r) for r in self.rows]
        for r in changed[5:]:
            r["mpob_po_t"] = 9e9
        self.assertEqual(g_before, median_gap(changed, 6, upto=5))

    def test_persistence_needs_consecutive_months(self):
        from palm.baselines import persistence
        # row 3 is 2026-05 and row 2 is 2024-09: not consecutive, so no persistence forecast
        self.assertIsNone(persistence(self.rows, 3))
        # Jun 2026 follows May 2026
        self.assertEqual(persistence(self.rows, 4), 1100000.0)

    def test_fingerprint_uses_complete_months_only(self):
        fp = fingerprint(self.rows)
        # Mar 2024 plus Jun to Oct 2026 have every category; May 2026 and the other historical rows lack some
        self.assertTrue(all(f["n"] == 6 for f in fp))

    def test_nov_has_no_mpob_value(self):
        self.assertIsNone(self.rows[-1]["mpob_po_t"])


if __name__ == "__main__":
    unittest.main()
