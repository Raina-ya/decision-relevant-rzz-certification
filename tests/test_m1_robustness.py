"""Model M1 (control-flip robustness): lemma check and widening behaviour."""

import cmath
import json
from math import asin, pi
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).resolve().parents[1]
P3 = sorted((ROOT / "results" / "hw_p3").glob("A/P3A1*.json"))


class LemmaM11(unittest.TestCase):
    def test_mixture_phase_bias_bounded_by_arcsin_two_p(self):
        rng = random.Random(11)
        for _ in range(2000):
            k = rng.randint(1, 64)
            phi_c, phi_o = rng.uniform(-pi, pi), rng.uniform(-pi, pi)
            p_gate = rng.uniform(0, 0.02)
            v0 = rng.uniform(0.3, 1.0)
            z0 = v0 * cmath.exp(1j * k * phi_c)
            z = (1 - p_gate) ** k * z0
            p_any = 1 - (1 - p_gate) ** k
            for j in range(k):  # first (irreversible) flip after gate j
                weight = (1 - p_gate) ** j * p_gate
                vh = v0 * rng.uniform(0.0, 1.0)
                z += weight * vh * cmath.exp(1j * (j * phi_c + (k - j) * phi_o))
            if 2 * p_any < 1:
                bias = abs(cmath.phase(z / z0))
                self.assertLessEqual(bias, asin(2 * p_any) + 1e-12)


@unittest.skipUnless(P3, "HW-P3 results not present")
class WideningOnHardwareData(unittest.TestCase):
    def test_m1_boxes_contain_m0_boxes(self):
        from analysis.hardware.analyze_hw_p3 import analyze_block, split_by_pair
        block = json.loads(P3[0].read_text(encoding="utf-8"))
        block = dict(block, pairs=block["pairs"][:6])
        block["records"] = [dict(r, pair_counts=r["pair_counts"][:6]) for r in block["records"]]
        m0 = {tuple(e["pair"]): e for e in analyze_block(block)}
        m1 = {tuple(e["pair"]): e for e in analyze_block(block, flip_widening=True)}
        checked = 0
        for pair, e0 in m0.items():
            e1 = m1[pair]
            self.assertEqual(e1["model"], "M1")
            if e0["epsilon"] is None or e1["epsilon"] is None:
                continue
            for key in ("epsilon", "a", "b"):
                self.assertLessEqual(e1[key][0], e0[key][0] + 1e-12)
                self.assertGreaterEqual(e1[key][1], e0[key][1] - 1e-12)
            checked += 1
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()
