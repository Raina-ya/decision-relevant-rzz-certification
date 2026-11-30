"""HW-P2 secondary certificates: spectral-spread Lipschitz constant and model M1.

Post-hoc, deterministic recomputation from the stored HW-P2 blocks (A1, A6,
A2, B1; k <= 64), no new data. Columns: M0 with the default grid bound
(points 5 for 2 qubits, 3 for 3 qubits; the reported primary), M0 with the
spread constant at the same and at 5 points, and M1 with the spread constant
at 5 points. Any grid density gives a valid bound; the 5-point 3-qubit
column was chosen after seeing the 3-point result.
[hardware-locked, exploratory pilot HW-P2; post-hoc analysis]
"""

from __future__ import annotations

import json
from pathlib import Path

import analysis.hardware.analyze_hw_p2 as h
from analysis.tolerance.instances import GeneratedDecision
from src.certify import certify, gamma_interval_grid_bound

ROOT = Path(__file__).resolve().parents[2]
BLOCKS = ("A/A1-decision-2q", "A/A6-sign-2q", "A/A2-decision-3q-pairA", "B/B1-decision-3q-pairB")
CHAIN_PAIRS = [[53, 54], [54, 55]]


def boxes(widening):
    out = []
    for name in BLOCKS:
        records = json.loads((ROOT / "results/hw_p2" / f"{name}.json").read_text(encoding="utf-8"))["records"]
        out += [e for e in h.analyze_probe_records(records, flip_widening=widening) if e.get("epsilon")]
    return out


def certificate(iid, residuals, points, lipschitz):
    rec = dict(h.load_family()[iid]); rec["edges"] = tuple(tuple(x) for x in rec["edges"])
    decision = GeneratedDecision(**rec)
    instance, first, second = decision.objects()
    pairs = CHAIN_PAIRS[: instance.qubits - 1]
    found = {}
    for which, cand in (("first", first), ("second", second)):
        bx = []
        for pair, theta in zip(pairs, cand.rzz_angles):
            match = [h._box(e) for e in residuals if e["pair"] == pair and abs(e["theta"] - theta) < 1e-12]
            if not match:
                return {"verdict": "not evaluable"}
            bx.append(match[0])
        found[which] = (tuple(b[0] for b in bx), tuple(b[1] for b in bx))
    g = gamma_interval_grid_bound(instance, first, second, *found["first"], *found["second"], 0.8, points,
                                  lipschitz=lipschitz)
    return {"interval": [g.lower, g.upper], "verdict": certify(g, decision.margin).value, "margin": decision.margin}


def main():
    m0, m1 = boxes(False), boxes(True)
    out = {"evidence": "[hardware-locked, exploratory pilot HW-P2; post-hoc analysis]", "rows": {}}
    for iid in ("path-2q", "path-2q-sign", "path-3q"):
        default_points = 5 if iid != "path-3q" else 3
        out["rows"][iid] = {
            "M0, edges constant (primary)": certificate(iid, m0, default_points, "edges"),
            "M0, spread constant": certificate(iid, m0, default_points, "spread"),
            "M0, spread constant, 5 points": certificate(iid, m0, 5, "spread"),
            "M1, spread constant, 5 points": certificate(iid, m1, 5, "spread"),
        }
    (ROOT / "results/hw_p2/secondary_bounds.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for iid, cols in out["rows"].items():
        for col, v in cols.items():
            print(iid, "|", col, "|", [round(x, 3) for x in v.get("interval", [])], v["verdict"])


if __name__ == "__main__":
    main()
