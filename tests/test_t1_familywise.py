"""Consistency checks for the all-angle family-wise HW-P3 delay-reference analysis."""

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ALL = ROOT / "results" / "hw_p3" / "t1_excess_familywise_all_angles.json"
LABEL = ROOT / "results" / "hw_p3" / "t1_excess_analysis.json"


@unittest.skipUnless(ALL.exists() and LABEL.exists(), "HW-P3 results not present")
class FamilywiseAllAngles(unittest.TestCase):
    def setUp(self):
        self.all = json.loads(ALL.read_text(encoding="utf-8"))
        self.label = json.loads(LABEL.read_text(encoding="utf-8"))

    def test_row_count_and_alpha(self):
        self.assertEqual(self.all["rows_total"], len(self.all["rows"]))
        self.assertEqual(self.all["rows_total"], 49 * 4 * 6 * 2)
        self.assertAlmostEqual(self.all["alpha_per_row"] * self.all["rows_total"], self.all["alpha_family"])

    def test_trigger_counts_consistent(self):
        rows = self.all["rows"]
        self.assertEqual(sum(r["triggered"] for r in rows), self.all["rows_triggered"])
        for r in rows:
            self.assertEqual(r["triggered"], r["excess"] - r["excess_radius"] > self.all["threshold"])

    def test_label_matched_rows_have_identical_excess(self):
        mine = {(tuple(r["pair"]), r["k"], r["role"]): r["excess"]
                for r in self.all["rows"] if abs(r["theta"] - 0.6118624420100085) < 1e-9}
        theirs = {(tuple(r["pair"]), r["k"], r["role"]): r["excess"] for r in self.label["rows"]}
        self.assertEqual(mine.keys(), theirs.keys())
        for key in mine:
            self.assertAlmostEqual(mine[key], theirs[key], places=12)

    def test_stricter_denominator_never_adds_triggers(self):
        strict = {(tuple(r["pair"]), r["k"], r["role"]) for r in self.all["rows"]
                  if r["triggered"] and abs(r["theta"] - 0.6118624420100085) < 1e-9}
        loose = {(tuple(r["pair"]), r["k"], r["role"]) for r in self.label["rows"] if r["triggered"]}
        self.assertTrue(strict <= loose)


if __name__ == "__main__":
    unittest.main()
