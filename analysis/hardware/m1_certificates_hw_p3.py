"""HW-P3 certificates under M0 + OD11 and under M1, per pair and chip-wide.

Columns per (instance, pair): M0 verdict with the OD11 v1 Z-conservation gate
and M1 widened verdict (theory/control_flip_robustness.md), each at per-pair
alpha = 0.05 and at chip-wide alpha = 0.05/49 (Bonferroni over pairs). Per
OD11 v2 the chip-wide M0 column keeps the diagnostic at the per-pair level.
[hardware-locked, exploratory pilot HW-P3; post-hoc analysis]
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from analysis.hardware.analyze_hw_p2 import load_family
from analysis.hardware.analyze_hw_p3 import analyze_block
from analysis.tolerance.instances import GeneratedDecision
from src.certify import certify, gamma_interval_grid_bound
from src.decision import EdgeError

ROOT = Path(__file__).resolve().parents[2]
INSTANCES = ("path-2q", "path-2q-sign")


def _box(e):
    mid = lambda iv: (iv[0] + iv[1]) / 2  # noqa: E731
    rad = lambda iv: (iv[1] - iv[0]) / 2  # noqa: E731
    return (EdgeError(mid(e["epsilon"]), mid(e["a"]), mid(e["b"])),
            EdgeError(rad(e["epsilon"]), rad(e["a"]), rad(e["b"])))


def entries_for(blocks, alpha, widening):
    out = {}
    for block in blocks:
        for e in analyze_block(block, alpha, widening):
            out[(tuple(e["pair"]), round(e["theta"], 4))] = e
    return out


def verdicts(boxes, diag_boxes=None):
    family = load_family()
    rows = []
    for iid in INSTANCES:
        rec = dict(family[iid]); rec["edges"] = tuple(tuple(x) for x in rec["edges"])
        decision = GeneratedDecision(**rec)
        instance, first, second = decision.objects()
        for pair in sorted({k[0] for k in boxes}):
            e1 = boxes.get((pair, round(first.rzz_angles[0], 4)))
            e2 = boxes.get((pair, round(second.rzz_angles[0], 4)))
            if not e1 or not e2 or e1["epsilon"] is None or e2["epsilon"] is None:
                rows.append({"instance": iid, "pair": list(pair), "verdict": "not evaluable"}); continue
            (m1, r1), (m2, r2) = _box(e1), _box(e2)
            g = gamma_interval_grid_bound(instance, first, second, (m1,), (r1,), (m2,), (r2,), 0.9, points=5)
            verdict = certify(g, decision.margin).value
            if diag_boxes is not None:
                d = [diag_boxes.get((pair, round(c.rzz_angles[0], 4))) for c in (first, second)]
                if verdict != "harmful" and any(z["status"] == "triggered" for e in d if e for z in e["z_conservation"]):
                    verdict = "inconclusive (model-inadequate)"
            rows.append({"instance": iid, "pair": list(pair), "interval": [g.lower, g.upper], "verdict": verdict})
    return rows


def main():
    blocks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "results/hw_p3").glob("[AB]/P3*.json"))]
    blocks = [b for b in blocks if "t1-reference" not in b["block"]]
    per_pair_m0 = entries_for(blocks, 0.05, False)
    columns = {
        "M0+OD11, per-pair": verdicts(per_pair_m0, per_pair_m0),
        "M0+OD11, chip-wide (diagnostic at per-pair level)": verdicts(entries_for(blocks, 0.05 / 49, False), per_pair_m0),
        "M1, per-pair": verdicts(entries_for(blocks, 0.05, True)),
        "M1, chip-wide": verdicts(entries_for(blocks, 0.05 / 49, True)),
    }
    summary = {col: {iid: dict(Counter(r["verdict"] for r in rows if r["instance"] == iid)) for iid in INSTANCES}
               for col, rows in columns.items()}
    out = {"evidence": "[hardware-locked, exploratory pilot HW-P3; post-hoc analysis]", "summary": summary,
           "columns": columns}
    (ROOT / "results/hw_p3/m1_certificates.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
