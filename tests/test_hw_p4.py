"""HW-P4 circuit semantics versus the exact layer-repeated decision model."""

from math import pi
import unittest

try:
    import qiskit  # noqa: F401
    HAVE_QISKIT = True
except ImportError:
    HAVE_QISKIT = False

from hardware.hw_p4_design import BETA_A, BETA_B, DEPTHS, THETA_A, THETA_B, decision_specs, transfer_specs
from src.decision import Candidate, EdgeError, MaxCutInstance
from src.deep_decision import (expected_cut_repeated, gamma_interval_repeated, ideal_gap_repeated,
                               signed_gap_repeated)

INSTANCE = MaxCutInstance(2, ((0, 1),))
A, B = Candidate(BETA_A, (THETA_A,)), Candidate(BETA_B, (THETA_B,))


def cut_from_circuit(circuit):
    from qiskit.quantum_info import Statevector

    bare = circuit.remove_final_measurements(inplace=False)
    probs = Statevector(bare).probabilities_dict()
    return sum(p for key, p in probs.items() if key[-1] != key[-2])


class DeepDecisionModel(unittest.TestCase):
    def test_depth_one_matches_p1_model(self):
        from src.decision import exact_expected_cut
        err = (EdgeError(0.03, -0.02, 0.01),)
        self.assertAlmostEqual(expected_cut_repeated(INSTANCE, A, 1, err), exact_expected_cut(INSTANCE, A, err), 12)

    def test_interval_contains_point_and_widens_with_depth(self):
        center, radius = (EdgeError(0.02, 0.0, -0.03),), (EdgeError(0.01, 0.02, 0.02),)
        widths = []
        for p in (1, 2, 4):
            lo, hi = gamma_interval_repeated(INSTANCE, A, B, p, center, radius, center, radius, points=3)
            point = signed_gap_repeated(INSTANCE, A, B, p, center, center)
            self.assertLessEqual(lo, point)
            self.assertGreaterEqual(hi, point)
            widths.append(hi - lo)
        self.assertLess(widths[0], widths[2])

    def test_interval_covers_random_box_points(self):
        import random
        rng = random.Random(7)
        c1, r1 = (EdgeError(0.1, -0.02, 0.03),), (EdgeError(0.02, 0.02, 0.02),)
        c2, r2 = (EdgeError(-0.1, 0.01, 0.0),), (EdgeError(0.03, 0.02, 0.02),)
        lo, hi = gamma_interval_repeated(INSTANCE, A, B, 4, c1, r1, c2, r2, points=3)
        for _ in range(300):
            e1 = EdgeError(*(c + rng.uniform(-r, r) for c, r in zip((0.1, -0.02, 0.03), (0.02,) * 3)))
            e2 = EdgeError(*(c + rng.uniform(-r, r) for c, r in zip((-0.1, 0.01, 0.0), (0.03, 0.02, 0.02))))
            g = signed_gap_repeated(INSTANCE, A, B, 4, (e1,), (e2,))
            self.assertTrue(lo - 1e-12 <= g <= hi + 1e-12)

    def test_prespecified_prediction_reverses_on_opposite_sign_residuals(self):
        # HW-P3 centers for pair (151, 152) at pi/16 and 1.348 (rounded); see HW-P4 protocol.
        self.assertGreater(ideal_gap_repeated(INSTANCE, A, B, 4), 0.15)
        g = signed_gap_repeated(INSTANCE, A, B, 4, (EdgeError(0.168, 0.0, 0.0),), (EdgeError(-0.174, 0.0, 0.0),))
        self.assertLess(g, 0.0)

    def test_specs(self):
        self.assertEqual(len(decision_specs()), len(DEPTHS) * 4)
        self.assertEqual(len(transfer_specs((THETA_A, THETA_B))), 3 * 4 * 3 * 2)


@unittest.skipUnless(HAVE_QISKIT, "qiskit not installed")
class CircuitSemantics(unittest.TestCase):
    def test_native_and_cz_circuits_match_model(self):
        from hardware.run_hw_p4 import decision_circuit
        for spec in decision_specs():
            cand = A if spec["candidate"] == "A" else B
            expected = expected_cut_repeated(INSTANCE, cand, spec["layers"])
            self.assertAlmostEqual(cut_from_circuit(decision_circuit(spec, 1)), expected, 9, spec)

    def test_residual_in_circuit_matches_model(self):
        from qiskit import QuantumCircuit
        eps, a, b, p = 0.07, -0.03, 0.02, 3
        qc = QuantumCircuit(2)
        qc.h([0, 1])
        for _ in range(p):
            qc.rzz(THETA_A + eps, 0, 1)
            qc.rz(a, 0)
            qc.rz(b, 1)
            qc.rx(2 * BETA_A, [0, 1])
        qc.measure_all()
        expected = expected_cut_repeated(INSTANCE, A, p, (EdgeError(eps, a, b),))
        self.assertAlmostEqual(cut_from_circuit(qc), expected, 9)

    def test_transfer_circuit_prepares_labelled_state(self):
        from qiskit.quantum_info import Statevector
        from hardware.run_hw_p4 import transfer_circuit
        for spec in transfer_specs((THETA_A,)):
            if spec["kind"] != "rzz":
                continue
            bare = transfer_circuit(spec, 1, 68e-9).remove_final_measurements(inplace=False)
            probs = Statevector(bare).probabilities_dict()
            expected = spec["prepared"]
            if spec["final_x"]:
                expected = "".join("1" if c == "0" else "0" for c in expected)
            self.assertAlmostEqual(probs.get(expected, 0.0), 1.0, 9)


if __name__ == "__main__":
    unittest.main()


class AnalysisOnSyntheticData(unittest.TestCase):
    def test_decision_outcomes_detect_reversal_and_preservation(self):
        from analysis.hardware.analyze_hw_p4 import decision_outcomes
        pairs = [[1, 2], [151, 152]]
        residual = {(1, 2): (EdgeError(), EdgeError()),
                    (151, 152): (EdgeError(0.168, 0, 0), EdgeError(-0.174, 0, 0))}
        records = []
        for spec in decision_specs():
            counts = []
            for pair in pairs:
                cand = A if spec["candidate"] == "A" else B
                err = residual[tuple(pair)][0 if spec["candidate"] == "A" else 1]
                if spec["implementation"] == "cz-decomposed":
                    err = EdgeError()
                cut = expected_cut_repeated(INSTANCE, cand, spec["layers"], (err,))
                n = 20000
                c = round(cut * n)
                counts.append({"01": c // 2, "10": c - c // 2, "00": n - c})
            records.append({"meta": spec, "pair_counts": counts})
        ideal = {p: (1 if ideal_gap_repeated(INSTANCE, A, B, p) > 0 else -1) for p in DEPTHS}
        out = {(tuple(o["pair"]), o["layers"], o["implementation"]): o["outcome"]
               for o in decision_outcomes({"pairs": pairs, "records": records}, ideal)}
        self.assertEqual(out[((151, 152), 4, "native-rzz")], "reversed")
        self.assertEqual(out[((151, 152), 4, "cz-decomposed")], "preserved")
        self.assertEqual(out[((1, 2), 4, "native-rzz")], "preserved")


class LeakageWitness(unittest.TestCase):
    def test_lemma_lw1_decay_cancels(self):
        import random
        rng = random.Random(5)
        for _ in range(500):
            d, L = rng.uniform(0, 0.3), rng.uniform(0, 0.1)
            e0, e1, r = rng.uniform(0, 0.05), rng.uniform(0, 0.05), rng.uniform(0.5, 1.0)
            p1 = (1 - d - L) * (1 - e1) + d * e0 + L * r
            p1x = (1 - d - L) * e0 + d * (1 - e1) + L * r
            s0 = (1 - e1) + e0
            self.assertAlmostEqual(p1 + p1x - s0, L * (2 * r - 1 + e1 - e0), 12)

    def test_analysis_detects_synthetic_gate_leakage(self):
        from analysis.hardware.analyze_hw_p4 import leakage_witness
        n, L, d, e0, e1, r = 20000, 0.08, 0.04, 0.01, 0.02, 0.9

        def q0_counts(p_one):
            ones = round(p_one * n)
            return {"01": ones, "00": n - ones}

        records = []
        for state in range(4):
            p = (1 - e1) if state & 1 else e0
            records.append({"meta": {"type": "readout", "prepared": state}, "pair_counts": [q0_counts(p)]})
        for kind, leak in (("rzz", L), ("delay", 0.0)):
            for fx in (False, True):
                p = ((1 - d - leak) * e0 + d * (1 - e1) if fx else (1 - d - leak) * (1 - e1) + d * e0) + leak * r
                meta = {"type": "transfer", "prepared": "01", "k": 16, "kind": kind,
                        "theta": 0.1 if kind == "rzz" else None, "final_x": fx}
                records.append({"meta": meta, "pair_counts": [q0_counts(p)]})
        rows = leakage_witness({"pairs": [[1, 2]], "records": records})
        gate = [x for x in rows if x["kind"] == "rzz" and x["qubit"] == 0]
        self.assertTrue(gate and gate[0]["gate_leakage_witness"])
        self.assertAlmostEqual(gate[0]["gate_minus_delay"], L * (2 * r - 1 + e1 - e0), 3)
