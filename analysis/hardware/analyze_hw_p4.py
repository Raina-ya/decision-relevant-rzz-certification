"""Prespecified HW-P4 analysis (written before the HW-P4 runs).

1. Decision: per pair, depth and implementation, the oriented measured gap
   (orientation from the ideal depth-p ordering) with a Hoeffding interval,
   Bonferroni over the two candidate means (alpha 0.05 per comparison).
   Outcome: preserved / reversed / undetermined.
2. Primary test (H1): pair (151, 152), depth 4, native: reversed. Control:
   the same pair and depth with CZ decomposition: preserved.
3. Agreement: for every (pair, depth) with a determined native outcome,
   whether it equals the HW-P3 point prediction (predictions_from_hw_p3.json),
   and, secondarily, the same-session point prediction from the P4 probe blocks.
4. Interleaved reference: control-|1> flip excess of probes over the delay
   reference in the same job (rule of t1_familywise_all_angles).
5. Transfer: per pair, prepared state and k, P(01<->10 exchange), P(decay to
   00) and P(leave prepared state), native RZZ minus delay.
Evidence label: [hardware-locked, exploratory pilot HW-P4].
"""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from math import log, sqrt
from pathlib import Path

from analysis.hardware.analyze_hw_p3 import analyze_block
from analysis.hardware.predict_hw_p4 import boxes_from_entries, predict

ROOT = Path(__file__).resolve().parents[2]
P4 = ROOT / "results" / "hw_p4"
ALPHA = 0.05
PRIMARY_PAIR, PRIMARY_DEPTH = (151, 152), 4


def _cut_fraction(counts: dict) -> tuple[float, int]:
    total = sum(counts.values())
    cut = sum(v for k, v in counts.items() if k[-1] != k[-2])
    return cut / total, total


def decision_outcomes(block: dict, ideal_sign: dict) -> list[dict]:
    """ideal_sign[(layers)] = +1 if candidate A is ideally better at that depth."""
    means = {}
    for r in block["records"]:
        m = r["meta"]
        if m.get("type") != "decision":
            continue
        for index, pair in enumerate(block["pairs"]):
            means[(tuple(pair), m["layers"], m["implementation"], m["candidate"])] = _cut_fraction(r["pair_counts"][index])
    out = []
    for (pair, layers, impl, cand), (fa, na) in sorted(means.items()):
        if cand != "A":
            continue
        fb, nb = means[(pair, layers, impl, "B")]
        s = ideal_sign[layers]
        gap = s * (fa - fb)
        radius = sqrt(log(4 / ALPHA) / (2 * na)) + sqrt(log(4 / ALPHA) / (2 * nb))
        outcome = "preserved" if gap - radius > 0 else "reversed" if gap + radius < 0 else "undetermined"
        out.append({"pair": list(pair), "layers": layers, "implementation": impl, "gap": gap,
                    "interval": [gap - radius, gap + radius], "outcome": outcome})
    return out


def probe_entries(block: dict) -> list[dict]:
    trimmed = dict(block)
    trimmed["records"] = [r for r in block["records"]
                          if not (r["meta"].get("type") == "probe" and r["meta"].get("control") == 1
                                  and r["meta"].get("circuit_kind") == "delay")]
    return analyze_block(trimmed)


def interleaved_excess(block: dict, threshold: float = 0.02) -> list[dict]:
    from analysis.hardware.analyze_hw_p2 import _bits
    from analysis.hardware.analyze_hw_p3 import split_by_pair
    sums = defaultdict(lambda: [0, 0])
    for pair, records in split_by_pair(block).items():
        for r in records:
            m = r["meta"]
            if m.get("type") != "probe" or m.get("control") != 1 or m.get("circuit_kind") not in ("probe", "delay"):
                continue
            zeros, total = _bits(r["counts"])
            sums[(pair, m["circuit_kind"], m["k"], m["role"])][0] += zeros[1]
            sums[(pair, m["circuit_kind"], m["k"], m["role"])][1] += total
    keys = [k for k in sums if k[1] == "probe" and (k[0], "delay", k[2], k[3]) in sums]
    alpha_row = ALPHA / max(1, len(keys))
    rows = []
    for pair, _, k, role in sorted(keys):
        pf, pn = sums[(pair, "probe", k, role)]
        df, dn = sums[(pair, "delay", k, role)]
        radius = sqrt(log(2 / alpha_row) / (2 * pn)) + sqrt(log(2 / alpha_row) / (2 * dn))
        excess = pf / pn - df / dn
        rows.append({"pair": list(pair), "k": k, "role": role, "excess": excess, "radius": radius,
                     "triggered": excess - radius > threshold})
    return rows


def transfer_summary(block: dict) -> list[dict]:
    rows = []
    for r in block["records"]:
        m = r["meta"]
        if m.get("type") != "transfer":
            continue
        for index, pair in enumerate(block["pairs"]):
            counts = r["pair_counts"][index]
            total = sum(counts.values())
            prep = m["prepared"]
            swapped = prep[::-1] if prep in ("01", "10") else None
            rows.append({"pair": pair, "prepared": prep, "k": m["k"], "kind": m["kind"], "theta": m["theta"],
                         "p_stay": counts.get(prep, 0) / total,
                         "p_swap": (counts.get(swapped, 0) / total) if swapped else None,
                         "p_00": counts.get("00", 0) / total, "shots": total})
    return rows


def main():
    blocks = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(P4.glob("[AB]/P4*.json"))}
    pred = json.loads((P4 / "predictions_from_hw_p3.json").read_text(encoding="utf-8"))
    from src.deep_decision import ideal_gap_repeated
    from analysis.hardware.predict_hw_p4 import INSTANCE, A, B
    ideal_sign = {p: (1 if ideal_gap_repeated(INSTANCE, A, B, p) > 0 else -1) for p in range(1, 6)}
    report = {"evidence": "[hardware-locked, exploratory pilot HW-P4]", "blocks": {}}
    p3_point = {(tuple(r["pair"]), r["layers"]): r.get("point_order") for r in pred["rows"]}
    session_entries = []
    for name, block in blocks.items():
        if block["kind"] == "decision":
            outcomes = decision_outcomes(block, ideal_sign)
            native = [o for o in outcomes if o["implementation"] == "native-rzz"]
            agree = Counter()
            for o in native:
                expected = p3_point.get((tuple(o["pair"]), o["layers"]))
                if o["outcome"] != "undetermined" and expected:
                    agree["agree" if o["outcome"] == expected else "disagree"] += 1
                else:
                    agree["undetermined or no prediction"] += 1
            primary = {o["implementation"]: o for o in outcomes
                       if tuple(o["pair"]) == PRIMARY_PAIR and o["layers"] == PRIMARY_DEPTH}
            report["blocks"][name] = {"outcomes": outcomes, "agreement_with_hw_p3_points": dict(agree),
                                      "primary_test": primary,
                                      "counts": {impl: dict(Counter((o["layers"], o["outcome"]) for o in outcomes
                                                                    if o["implementation"] == impl).most_common())
                                                 for impl in ("native-rzz", "cz-decomposed")}}
        elif block["kind"] == "probe":
            entries = probe_entries(block)
            session_entries.extend(entries)
            excess = interleaved_excess(block)
            report["blocks"][name] = {"entries": entries, "interleaved_excess": excess,
                                      "triggered_rows": sum(r["triggered"] for r in excess),
                                      "triggered_pairs": sorted({tuple(r["pair"]) for r in excess if r["triggered"]})}
        elif block["kind"] == "transfer":
            report["blocks"][name] = {"rows": transfer_summary(block)}
    if session_entries:
        pairs = [tuple(p) for p in json.loads((ROOT / "results/hw_p3/matching.json").read_text())["pairs"]]
        report["same_session_predictions"] = predict(boxes_from_entries(session_entries), pairs)
    (P4 / "analysis.json").write_text(json.dumps(report, default=list) + "\n", encoding="utf-8")
    for name, b in report["blocks"].items():
        if "primary_test" in b:
            print(name, "primary:", {k: (v["outcome"], [round(x, 3) for x in v["interval"]]) for k, v in b["primary_test"].items()},
                  "agreement:", b["agreement_with_hw_p3_points"])
        if "triggered_rows" in b:
            print(name, "interleaved excess triggered rows:", b["triggered_rows"], "pairs:", len(b["triggered_pairs"]))
    return report


if __name__ == "__main__":
    main()
