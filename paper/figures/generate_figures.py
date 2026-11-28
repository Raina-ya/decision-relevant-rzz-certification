"""Generate manuscript figures from committed exploratory and simulation data.

This script is read-only with respect to results/.  Its outputs are manuscript
figures, not new experimental evidence.  Hardware panels retain the evidence
labels of their source files.
"""

from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[2] / "work/matplotlib"))

import matplotlib.pyplot as plt
import numpy as np

from analysis.hardware.analyze_hw_p3 import analyze_block


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def load_json(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def p3_entries() -> list[dict]:
    entries: list[dict] = []
    for path in sorted((ROOT / "results/hw_p3").glob("[AB]/P3*.json")):
        block = json.loads(path.read_text(encoding="utf-8"))
        if "t1-reference" not in block["block"]:
            entries.extend(analyze_block(block))
    return entries


def save(fig: plt.Figure, stem: str) -> None:
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def residual_map(entries: list[dict]) -> None:
    pairs = sorted({tuple(row["pair"]) for row in entries})
    angles = sorted({round(float(row["theta"]), 12) for row in entries})
    index = {(tuple(row["pair"]), round(float(row["theta"]), 12)): row for row in entries}
    values = np.full((len(pairs), len(angles)), np.nan)
    for i, pair in enumerate(pairs):
        for j, theta in enumerate(angles):
            row = index.get((pair, theta))
            if row is not None and row["epsilon"] is not None:
                values[i, j] = 0.5 * (row["epsilon"][0] + row["epsilon"][1])

    names = {0.1963: r"$\pi/16$", 0.3927: r"$\pi/8$", 0.6119: "0.6119", 1.348: "1.348"}
    fig, ax = plt.subplots(figsize=(13.6, 2.9))
    vmax = max(abs(np.nanmin(values)), abs(np.nanmax(values)))
    image = ax.imshow(values.T, aspect="auto", cmap="coolwarm", vmin=-vmax, vmax=vmax)
    ax.set_yticks(range(len(angles)), [names.get(round(x, 4), f"{x:.4g}") for x in angles])
    ax.set_xticks(range(len(pairs)), [f"{a}-{b}" for a, b in pairs], fontsize=6.5, rotation=90)
    ax.set_ylabel(r"angle $\theta$ (rad)")
    ax.set_xlabel("Disjoint physical pair")
    ax.set_title(r"HW-P3 angle-local $\hat\epsilon$ centers (white: not identified)")
    colorbar = fig.colorbar(image, ax=ax, pad=0.01, fraction=0.03)
    colorbar.set_label(r"$\hat\epsilon$ (rad/gate)")
    save(fig, "hw_p3_residual_map")


def sign_changing(entries: list[dict], ax) -> None:
    selected = {(151, 152), (27, 28), (87, 88)}
    for pair in sorted(selected):
        rows = sorted(
            (row for row in entries if tuple(row["pair"]) == pair and row["epsilon"] is not None),
            key=lambda row: row["theta"],
        )
        x = np.array([row["theta"] for row in rows])
        lo = np.array([row["epsilon"][0] for row in rows])
        hi = np.array([row["epsilon"][1] for row in rows])
        center = 0.5 * (lo + hi)
        ax.errorbar(x, center, yerr=np.vstack((center - lo, hi - center)), marker="o", capsize=3,
                    label=f"pair {pair[0]}-{pair[1]}")
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xlabel(r"Native $R_{ZZ}$ angle $\theta$ (rad)")
    ax.set_ylabel(r"$\hat\epsilon$ interval (rad per gate)")
    ax.set_title("(a) Three sign-changing residual patterns")
    ax.legend(frameon=False, ncol=1, fontsize=8)
    ax.grid(alpha=0.25)


def t1_excess(ax) -> None:
    rows = load_json("results/hw_p3/t1_excess_familywise_all_angles.json")["rows"]
    grouped: dict[float, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[round(float(row["theta"]), 4)][int(row["k"])].append(float(row["excess"]))
    names = {0.1963: r"$\pi/16$", 0.3927: r"$\pi/8$", 0.6119: "0.6119", 1.348: "1.348"}
    for theta, color in zip(sorted(grouped), ("#4C78A8", "#F58518", "#E45756", "#54A24B")):
        ks = sorted(grouped[theta])
        med = np.array([np.median(grouped[theta][k]) for k in ks])
        low = np.array([np.quantile(grouped[theta][k], 0.25) for k in ks])
        high = np.array([np.quantile(grouped[theta][k], 0.75) for k in ks])
        ax.plot(ks, med, marker="o", color=color, label=rf"$\theta=${names.get(theta, theta)}")
        ax.fill_between(ks, low, high, alpha=0.12, color=color)
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.axhline(0.02, color="gray", linewidth=0.8, linestyle="--", label="0.02 excess threshold")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16, 32], ["1", "2", "4", "8", "16", "32"])
    ax.set_xlabel("Repetition depth k")
    ax.set_ylabel("Probe-minus-delay control-flip rate")
    ax.set_title("(b) Control-flip excess over the delay reference")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    ax.grid(alpha=0.25)


def hw_p3_panels(entries: list[dict]) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(13.6, 4.0))
    sign_changing(entries, left)
    t1_excess(right)
    fig.text(0.5, -0.03, "(a) [hardware-locked, exploratory pilot HW-P3]; (b) median and interquartile range over "
             "49 pairs and both roles, [hardware-locked, exploratory pilot HW-P3; result-informed amendment]",
             ha="center", fontsize=8)
    fig.tight_layout()
    save(fig, "hw_p3_sign_and_t1")


def c7_orbit() -> None:
    from analysis.hardware.analyze_hw_p2 import load_family
    from analysis.tolerance.average_metric import average_gate_fidelity
    from analysis.tolerance.instances import GeneratedDecision
    from src.decision import EdgeError, signed_gap

    record = dict(load_family()["path-2q-sign"])
    record["edges"] = tuple(tuple(edge) for edge in record["edges"])
    decision = GeneratedDecision(**record)
    instance, first, second = decision.objects()
    eps = np.linspace(-0.4, 0.4, 161)
    gamma = np.array([signed_gap(instance, first, second, (EdgeError(float(x), 0.0, 0.0),)) for x in eps])
    fidelity = np.array([average_gate_fidelity((float(x), 0.0, 0.0)) for x in eps])
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(6.8, 4.6), sharex=True, gridspec_kw={"height_ratios": (2, 1)})
    top.plot(eps, gamma, color="#4C78A8")
    top.axhline(decision.margin, color="#54A24B", linestyle="--", linewidth=0.9, label=f"margin m = {decision.margin:.3f}")
    top.axhline(0.0, color="#E45756", linewidth=0.9, label="decision reverses below 0")
    for x in (-0.28, 0.28):
        g = signed_gap(instance, first, second, (EdgeError(x, 0.0, 0.0),))
        top.plot([x], [g], "ko")
        top.annotate(rf"$\epsilon={x:+.2f}$: $\gamma={g:.3f}$", (x, g), textcoords="offset points",
                     xytext=(-58 if x > 0 else 6, 8), fontsize=8)
    top.set_ylabel(r"signed gap $\gamma$")
    top.set_title(r"path-2q-sign: equal spectral metrics, opposite decisions")
    top.legend(frameon=False, fontsize=8, loc="lower right")
    top.grid(alpha=0.25)
    bottom.plot(eps, fidelity, color="#F58518")
    bottom.axvline(-0.28, color="gray", linewidth=0.6, linestyle=":")
    bottom.axvline(0.28, color="gray", linewidth=0.6, linestyle=":")
    bottom.set_ylabel(r"$F_{\rm avg}$")
    bottom.set_xlabel(r"common $ZZ$ residual $\epsilon$ (rad per gate), $a=b=0$")
    bottom.grid(alpha=0.25)
    fig.text(0.5, -0.02, "[exact, development]", ha="center", fontsize=8)
    save(fig, "c7_sign_witness")


def certificate_forest() -> None:
    rows = [r for r in load_json("results/hw_p3/certificate_map.json") if r["instance"] == "path-2q-sign"]
    rows.sort(key=lambda r: (r["gamma_interval"] is None, (r["gamma_interval"] or [0, 0])[0]))
    fig, ax = plt.subplots(figsize=(6.8, 7.4))
    colors = {"harmless": "#54A24B", "inconclusive (model-inadequate)": "#E45756", "inconclusive": "#9D9D9D"}
    seen = set()
    for i, r in enumerate(rows):
        if r["gamma_interval"] is None:
            continue
        lo, hi = r["gamma_interval"]
        verdict = r["od11_verdict"]
        label = None if verdict in seen else verdict.replace("inconclusive (model-inadequate)", "model-inadequate")
        seen.add(verdict)
        ax.plot([lo, hi], [i, i], color=colors.get(verdict, "black"), linewidth=2, label=label)
        ax.plot([r["gamma_point"]], [i], "k.", markersize=3)
    margin = rows[0]["margin"]
    ax.axvline(margin, color="#54A24B", linestyle="--", linewidth=0.9)
    ax.axvline(0.0, color="#E45756", linewidth=0.9)
    ax.set_yticks(range(len(rows)), [f"{a}-{b}" for a, b in (r["pair"] for r in rows)], fontsize=6)
    ax.set_xlim(-0.05, 0.4)
    ax.set_xlabel(r"grid-bound $\gamma$ interval (clipped to [-0.05, 0.4]); dashed: margin $m$")
    ax.set_ylabel("Physical pair")
    ax.set_title("HW-P3 per-pair certificates for path-2q-sign")
    ax.legend(frameon=True, fontsize=7, loc="center left", framealpha=0.95, title="OD11 (prespecified)", title_fontsize=7)
    ax.grid(alpha=0.2, axis="x")
    fig.text(0.5, 0.0, "two pairs with very wide intervals extend beyond the axis; "
             "[hardware-locked, exploratory pilot HW-P3]", ha="center", fontsize=7.5)
    save(fig, "hw_p3_certificate_forest")


def g3_power() -> None:
    rows = load_json("analysis/simulation/g3_development_grid.json")
    if isinstance(rows, dict):
        rows = rows.get("summaries", rows.get("cells", rows.get("results", [])))
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    for epsilon, marker in ((-0.4, "s"), (-0.2, "x"), (0.0, "o"), (0.1, "^")):
        subset = sorted((row for row in rows if abs(float(row["epsilon"]) - epsilon) < 1e-12),
                        key=lambda row: row["shots_per_phase"])
        if not subset:
            continue
        y = []
        for row in subset:
            true_class = row["true_class"]
            y.append(row["harmful_rate"] if true_class == "harmful" else
                     row["harmless_rate"] if true_class == "harmless" else
                     row["inconclusive_rate"])
        ax.plot([row["shots_per_phase"] for row in subset], y, marker=marker,
                label=rf"$\epsilon={epsilon:g}$ ({subset[0]['true_class']})")
    ax.set_xscale("log", base=2)
    ax.set_xticks([500, 1000, 2000, 4000], ["500", "1000", "2000", "4000"])
    ax.set_ylim(-0.03, 1.03)
    ax.set_xlabel("Shots per phase")
    ax.set_ylabel("Correct non-inconclusive rate\n(gray zone: inconclusive rate)")
    ax.set_title("Seeded G3 development grid")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    ax.grid(alpha=0.25)
    fig.text(0.5, -0.05, "1,000 trials per cell; [sim, development]; G3 not evaluated", ha="center", fontsize=8)
    save(fig, "g3_development_power")


def main() -> None:
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "figure.dpi": 150})
    entries = p3_entries()
    residual_map(entries)
    hw_p3_panels(entries)
    g3_power()
    c7_orbit()
    certificate_forest()


if __name__ == "__main__":
    main()
