"""Family-wise matched-delay excess over all four HW-P3 probe angles.

The P3B3 delay circuits contain no RZZ: each waits k times the single,
angle-independent RZZ duration used to build every HW-P3 block, so they are
matched in elapsed time to the probe circuits at every angle. (The theta
stored in the delay metadata is a placeholder.) This script applies the rule
of `analyze_hw_p3.t1_excess_analysis` (Bonferroni over all rows, family-wise
alpha = 0.05, trigger if the excess lower bound exceeds 0.02) to every
(pair, angle, k, role) row instead of the rows whose placeholder label
matched. They are not matched in acquisition time (reference taken 18-28 min
after the probes). [hardware-locked, exploratory pilot HW-P3; result-informed
amendment]
"""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from math import log, sqrt
from pathlib import Path

from analysis.hardware.analyze_hw_p2 import _bits
from analysis.hardware.analyze_hw_p3 import split_by_pair

ALPHA, THRESHOLD = 0.05, 0.02
ROOT = Path(__file__).resolve().parents[2]


def main() -> dict:
    blocks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "results" / "hw_p3").glob("[AB]/P3*.json"))]
    ref = [b for b in blocks if "t1-reference" in b["block"]]
    assert len(ref) == 1
    sums = defaultdict(lambda: [0, 0])
    for block in blocks:
        is_ref = block is ref[0]
        for pair, records in split_by_pair(block).items():
            for r in records:
                m = r["meta"]
                if m.get("type") != "probe" or m.get("control") != 1 or m.get("circuit_kind") not in ("probe", "delay"):
                    continue
                zeros, total = _bits(r["counts"])
                key = (pair, None if is_ref else m["theta"], m["k"], m["role"])
                sums[key][0] += zeros[1]
                sums[key][1] += total
    probe_keys = [k for k in sums if k[1] is not None and (k[0], None, k[2], k[3]) in sums]
    alpha_row = ALPHA / len(probe_keys)
    rows = []
    for pair, theta, k, role in sorted(probe_keys):
        pf, pn = sums[(pair, theta, k, role)]
        df, dn = sums[(pair, None, k, role)]
        radius = sqrt(log(2 / alpha_row) / (2 * pn)) + sqrt(log(2 / alpha_row) / (2 * dn))
        excess = pf / pn - df / dn
        rows.append({"pair": list(pair), "theta": theta, "k": k, "role": role, "probe_rate": pf / pn,
                     "delay_rate": df / dn, "excess": excess, "excess_radius": radius,
                     "triggered": excess - radius > THRESHOLD})
    trig = [r for r in rows if r["triggered"]]
    out = {"evidence": "[hardware-locked, exploratory pilot HW-P3; result-informed amendment]",
           "alpha_family": ALPHA, "alpha_per_row": alpha_row, "threshold": THRESHOLD, "rows_total": len(rows),
           "rows_triggered": len(trig),
           "triggered_pairs": sorted({tuple(r["pair"]) for r in trig}),
           "triggered_by_theta": {str(round(t, 4)): n for t, n in sorted(Counter(r["theta"] for r in trig).items())},
           "triggered_by_k": {str(k): n for k, n in sorted(Counter(r["k"] for r in trig).items())},
           "rows": rows}
    (ROOT / "results" / "hw_p3" / "t1_excess_familywise_all_angles.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print({k: v for k, v in o.items() if k != "rows"})
