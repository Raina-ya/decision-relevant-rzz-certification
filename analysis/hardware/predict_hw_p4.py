"""Prespecified HW-P4 decision predictions from the HW-P3 residual boxes.

Written and committed before any HW-P4 hardware run. For every pair and depth
p = 1..5 it records the ideal oriented gap, the point prediction from the
HW-P3 box centers, the certified interval over the HW-P3 boxes (grid + layer
Lipschitz remainder), and the three-outcome verdict with margin = |ideal|/2.
[exact computation on hardware-locked, exploratory pilot HW-P3 inputs]
"""

from __future__ import annotations

import json
from pathlib import Path

from analysis.hardware.analyze_hw_p3 import analyze_block
from hardware.hw_p4_design import BETA_A, BETA_B, DEPTHS, THETA_A, THETA_B
from src.decision import Candidate, EdgeError, MaxCutInstance
from src.deep_decision import gamma_interval_repeated, ideal_gap_repeated, signed_gap_repeated

ROOT = Path(__file__).resolve().parents[2]
INSTANCE = MaxCutInstance(2, ((0, 1),))
A, B = Candidate(BETA_A, (THETA_A,)), Candidate(BETA_B, (THETA_B,))


def boxes_from_entries(entries):
    out = {}
    for e in entries:
        if e["epsilon"] is None:
            continue
        mid = lambda iv: (iv[0] + iv[1]) / 2  # noqa: E731
        rad = lambda iv: (iv[1] - iv[0]) / 2  # noqa: E731
        out[(tuple(e["pair"]), round(e["theta"], 4))] = (
            EdgeError(mid(e["epsilon"]), mid(e["a"]), mid(e["b"])),
            EdgeError(rad(e["epsilon"]), rad(e["a"]), rad(e["b"])))
    return out


def predict(boxes, pairs, points=3):
    rows = []
    for pair in pairs:
        a, b = boxes.get((pair, round(THETA_A, 4))), boxes.get((pair, round(THETA_B, 4)))
        for p in DEPTHS:
            ideal = ideal_gap_repeated(INSTANCE, A, B, p)
            margin = abs(ideal) / 2
            row = {"pair": list(pair), "layers": p, "ideal_oriented_gap": abs(ideal), "margin": margin}
            if a is None or b is None:
                row.update({"verdict": "not evaluable"})
            else:
                point = signed_gap_repeated(INSTANCE, A, B, p, (a[0],), (b[0],))
                lo, hi = gamma_interval_repeated(INSTANCE, A, B, p, (a[0],), (a[1],), (b[0],), (b[1],), points)
                verdict = "harmless" if lo >= margin else "harmful" if hi < 0 else "inconclusive"
                row.update({"point": point, "interval": [lo, hi], "verdict": verdict,
                            "point_order": "preserved" if point > 0 else "reversed"})
            rows.append(row)
    return rows


def main():
    entries = []
    for path in sorted((ROOT / "results" / "hw_p3").glob("[AB]/P3*.json")):
        block = json.loads(path.read_text(encoding="utf-8"))
        if "t1-reference" not in block["block"]:
            entries.extend(analyze_block(block))
    pairs = [tuple(p) for p in json.loads((ROOT / "results/hw_p3/matching.json").read_text())["pairs"]]
    rows = predict(boxes_from_entries(entries), pairs)
    reversed_ = [(r["pair"], r["layers"]) for r in rows if r.get("point_order") == "reversed"]
    out = {"evidence": "[exact computation on hardware-locked, exploratory pilot HW-P3 inputs]",
           "decision": {"candidate_A": {"theta": THETA_A, "beta": BETA_A},
                        "candidate_B": {"theta": THETA_B, "beta": BETA_B}},
           "point_reversals": reversed_, "rows": rows}
    path = ROOT / "results" / "hw_p4" / "predictions_from_hw_p3.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("point reversals:", reversed_)
    from collections import Counter
    for p in DEPTHS:
        print(p, dict(Counter(r["verdict"] for r in rows if r["layers"] == p)))


if __name__ == "__main__":
    main()
