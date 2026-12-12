"""Run from the repo root:  python -m unittest discover tests"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "calcs"))
sys.path.insert(0, str(ROOT / "evaluation"))

import storm_acceptance as sa  # noqa: E402
import check_submission as cs  # noqa: E402


class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {r.run: r for r in sa.evaluate()}

    def test_dispositions_match_answer_key(self):
        for run, k in cs.KEY["runs"].items():
            self.assertEqual(self.runs[run].disposition, k["disposition"], run)

    def test_totals_match_answer_key(self):
        t = cs.KEY["totals"]
        self.assertEqual(sum(r.certified_lf for r in self.runs.values()), t["certified_lf"])
        self.assertEqual(sum(r.withheld_lf for r in self.runs.values()), t["withheld_lf"])
        usd = sum(r.certified_lf * r.unit_price for r in self.runs.values())
        self.assertAlmostEqual(usd, t["certified_usd"], places=2)

    def test_sd4_slope(self):
        self.assertAlmostEqual(self.runs["SD-4"].asbuilt_slope_pct, 0.38125, places=5)

    def test_sd7_separation_is_10_in(self):
        r = self.runs["SD-7"]
        top = r.invert_at(60) + r.outside_rise_ft
        self.assertAlmostEqual((95.80 - top) * 12, 10.0, places=1)

    def test_sd6_crossing_clears(self):
        self.assertFalse(any("3.5.5" in c for c in self.runs["SD-6"].conditions))


class GraderTests(unittest.TestCase):
    def score(self, name):
        rows = cs.grade(ROOT / "evaluation" / "sample_submissions" / name)
        return sum(r.weight for r in rows if r.passed), sum(r.weight for r in rows)

    def test_correct_submission_scores_100(self):
        earned, total = self.score("correct.csv")
        self.assertEqual(earned, total)

    def test_wrong_submission_fails(self):
        earned, total = self.score("wrong.csv")
        self.assertLess(earned / total, 0.6)


if __name__ == "__main__":
    unittest.main()
