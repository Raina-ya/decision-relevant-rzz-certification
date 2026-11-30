"""The spectral-spread Lipschitz constant gives valid and tighter gamma intervals."""

import random
import unittest

from analysis.hardware.analyze_hw_p2 import load_family
from analysis.tolerance.instances import GeneratedDecision
from src.certify import cut_spread, gamma_interval_grid_bound
from src.decision import EdgeError, signed_gap_per_candidate


def objects(iid):
    rec = dict(load_family()[iid]); rec["edges"] = tuple(tuple(x) for x in rec["edges"])
    return GeneratedDecision(**rec).objects()


class SpreadBound(unittest.TestCase):
    def test_spread_values(self):
        self.assertEqual(cut_spread(objects("path-2q")[0]), 0.5)
        self.assertEqual(cut_spread(objects("path-3q")[0]), 1.0)

    def test_valid_and_tighter_on_random_boxes(self):
        rng = random.Random(3)
        for iid in ("path-2q-sign", "path-3q"):
            inst, c1, c2 = objects(iid)
            n = len(inst.edges)
            for _ in range(5):
                cen1 = tuple(EdgeError(*(rng.uniform(-0.05, 0.05) for _ in range(3))) for _ in range(n))
                cen2 = tuple(EdgeError(*(rng.uniform(-0.05, 0.05) for _ in range(3))) for _ in range(n))
                rad = tuple(EdgeError(0.03, 0.03, 0.03) for _ in range(n))
                pts = 3 if n > 1 else 5
                wide = gamma_interval_grid_bound(inst, c1, c2, cen1, rad, cen2, rad, 0.9, points=pts)
                tight = gamma_interval_grid_bound(inst, c1, c2, cen1, rad, cen2, rad, 0.9, points=pts, lipschitz="spread")
                self.assertLess(tight.upper - tight.lower, wide.upper - wide.lower)
                for _ in range(200):
                    e1 = tuple(EdgeError(*(getattr(c, f) + rng.uniform(-0.03, 0.03) for f in ("epsilon", "local_left", "local_right"))) for c in cen1)
                    e2 = tuple(EdgeError(*(getattr(c, f) + rng.uniform(-0.03, 0.03) for f in ("epsilon", "local_left", "local_right"))) for c in cen2)
                    g = signed_gap_per_candidate(inst, c1, c2, e1, e2)
                    self.assertTrue(tight.lower - 1e-12 <= g <= tight.upper + 1e-12)


if __name__ == "__main__":
    unittest.main()
