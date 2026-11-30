"""Hardware-calibrated shot requirements for multi-edge and deep decisions (G3).

Deterministic projection, not Monte Carlo: measured M0 residual boxes are
kept at their centers and their radii are scaled by sqrt(n0 / n) for a shot
multiplier n / n0, the leading-order Hoeffding scaling at a fixed
union-bound size. The verdict of the certified interval (spread constant,
5-point grid) is recorded per multiplier.

Inputs: HW-P2 boxes for path-3q (chain 53-54-55, k <= 64); HW-P3 boxes for
the layer-repeated decision path-2q-deep on pairs (53, 54) and (151, 152).
Limitations: the M1 widening is a bias floor that does not shrink with n;
centers are treated as fixed, so the curve is a design aid, not a power
probability. [hardware-locked inputs; projection, development]
"""

from __future__ import annotations

import json
from math import sqrt
from pathlib import Path

import analysis.hardware.analyze_hw_p2 as h
from analysis.hardware.analyze_hw_p3 import analyze_block
from analysis.hardware.hw_p2_secondary_bounds import boxes as hw_p2_boxes
from analysis.hardware.predict_hw_p4 import A, B, INSTANCE, boxes_from_entries
from analysis.tolerance.instances import GeneratedDecision
from src.certify import certify, gamma_interval_grid_bound
from src.decision import EdgeError
from src.deep_decision import gamma_interval_repeated, ideal_gap_repeated

ROOT = Path(__file__).resolve().parents[2]
MULTIPLIERS = (0.25, 0.5, 1, 2, 4, 8, 16)


def scaled(box, factor):
    center, radius = box
    return center, EdgeError(radius.epsilon * factor, radius.local_left * factor, radius.local_right * factor)


def path3q_curve():
    residuals = hw_p2_boxes(False)
    rec = dict(h.load_family()["path-3q"]); rec["edges"] = tuple(tuple(x) for x in rec["edges"])
    decision = GeneratedDecision(**rec)
    instance, first, second = decision.objects()
    pairs = [[53, 54], [54, 55]]

    def lookup(pair, theta):
        return [h._box(e) for e in residuals if e["pair"] == pair and abs(e["theta"] - theta) < 1e-12][0]

    base = {w: [lookup(p, t) for p, t in zip(pairs, c.rzz_angles)] for w, c in (("f", first), ("s", second))}
    rows = []
    for mult in MULTIPLIERS:
        f = 1 / sqrt(mult)
        bf = [scaled(b, f) for b in base["f"]]; bs = [scaled(b, f) for b in base["s"]]
        g = gamma_interval_grid_bound(instance, first, second, tuple(b[0] for b in bf), tuple(b[1] for b in bf),
                                      tuple(b[0] for b in bs), tuple(b[1] for b in bs), 0.8, 5, lipschitz="spread")
        rows.append({"shot_multiplier": mult, "interval": [g.lower, g.upper],
                     "verdict": certify(g, decision.margin).value})
    return {"instance": "path-3q", "margin": decision.margin, "rows": rows}


def deep_curves():
    entries = []
    for path in sorted((ROOT / "results/hw_p3").glob("[AB]/P3*.json")):
        block = json.loads(path.read_text(encoding="utf-8"))
        if "t1-reference" not in block["block"]:
            entries += analyze_block(block)
    boxes = boxes_from_entries(entries)
    out = []
    for pair in ((53, 54), (151, 152)):
        a, b = boxes[(pair, round(A.rzz_angles[0], 4))], boxes[(pair, round(B.rzz_angles[0], 4))]
        for p in (1, 2, 3, 4, 5):
            margin = abs(ideal_gap_repeated(INSTANCE, A, B, p)) / 2
            needed = None
            rows = []
            for mult in MULTIPLIERS + (32, 64, 128):
                f = 1 / sqrt(mult)
                sa, sb = scaled(a, f), scaled(b, f)
                lo, hi = gamma_interval_repeated(INSTANCE, A, B, p, (sa[0],), (sa[1],), (sb[0],), (sb[1],), 5,
                                                 lipschitz="spread")
                verdict = "harmless" if lo >= margin else "harmful" if hi < 0 else "inconclusive"
                rows.append({"shot_multiplier": mult, "interval": [lo, hi], "verdict": verdict})
                if needed is None and verdict != "inconclusive":
                    needed = (mult, verdict)
            out.append({"pair": list(pair), "layers": p, "margin": margin,
                        "first_decisive_multiplier": needed, "rows": rows})
    return out


def main():
    result = {"evidence": "[hardware-locked inputs; projection, development]",
              "path_3q": path3q_curve(), "path_2q_deep": deep_curves()}
    (ROOT / "analysis/power/hardware_calibrated_power.json").write_text(json.dumps(result, indent=1) + "\n",
                                                                       encoding="utf-8")
    print("path-3q:", [(r["shot_multiplier"], r["verdict"], [round(x, 3) for x in r["interval"]])
                       for r in result["path_3q"]["rows"]])
    for c in result["path_2q_deep"]:
        print(c["pair"], "p", c["layers"], "margin", round(c["margin"], 3), "first decisive:", c["first_decisive_multiplier"])


if __name__ == "__main__":
    main()
