"""HW-P4: depth-resolved decision test with a prespecified flip prediction.

Exploratory pilot following HW-P3. All blocks run on the 49 disjoint pairs of
results/hw_p3/matching.json in parallel (98 qubits per circuit).

D-blocks: layer-repeated 2-qubit QAOA decision `path-2q-deep` with candidates
A = (theta pi/16, beta 0.25) and B = (theta 1.348, beta -1.25), depth p = 1..5,
native RZZ and CZ-decomposed. Using the HW-P3 residual centers, the depth-4
decision on pair (151, 152) is predicted to reverse (point gamma -0.139 versus
ideal +0.152), while every other evaluable pair keeps the ideal order at all
depths (docs/protocol/HW-P4_protocol.md).

P-blocks: probes at the two decision angles with the elapsed-time-matched
control-|1> delay reference interleaved in the same job (HW-P3 lesson).

T-blocks: population-transfer diagnostic. Computational states |01>, |10>,
|11> under k native RZZ or an equal delay, read in the Z basis, separating
exchange-like transfer (|01> <-> |10>), relaxation (toward |00>) and
gate-associated flips from idle decay.

Outputs carry [hardware-locked, exploratory pilot HW-P4].
"""

from __future__ import annotations

from dataclasses import dataclass
from math import pi

from hardware.hw_p2_design import angle_keys, zero_keys
from src.probes import ANALYSIS_PHASES
from src.types import CircuitKind, ProbeKey

THETA_A, BETA_A = pi / 16, 0.25
THETA_B, BETA_B = 1.3479504370305563, -1.25
DEPTHS = (1, 2, 3, 4, 5)
KS_P4 = (1, 2, 4, 8, 16, 32)
KS_TRANSFER = (1, 4, 16, 64)
SEED = 20261130


@dataclass(frozen=True, slots=True)
class P4Block:
    name: str
    kind: str  # "probe", "decision", "transfer"
    shots: int
    purpose: str
    keys: tuple[ProbeKey, ...] = ()
    thetas: tuple[float, ...] = ()
    layers: tuple[int, ...] = DEPTHS


def interleaved_probe_keys(theta: float) -> tuple[ProbeKey, ...]:
    reference = tuple(ProbeKey(theta, k, 1, role, phase, CircuitKind.DELAY)
                      for k in KS_P4 for role in (1, 2) for phase in ANALYSIS_PHASES)
    return angle_keys((theta,), KS_P4) + zero_keys() + reference


def probe_block(name, theta, shots, purpose):
    return P4Block(name, "probe", shots, purpose, keys=interleaved_probe_keys(theta), thetas=(theta,))


PLANS_P4: dict[str, tuple[P4Block, ...]] = {
    # Budget priority (fixed 2026-11-30 before any run): H1 decision scan, then
    # high-precision residuals at the two decision angles (3.5x HW-P3 shots, the
    # projected minimum for an M0 harmful certificate on (151, 152) at p = 4 is 3x),
    # then the transfer and leakage diagnostic.
    "A": (
        P4Block("P4A1-decision-depth", "decision", 12000, "depth 1-5 decision, native and CZ, all pairs"),
        probe_block("P4A2-probe-pi16-interleaved", THETA_A, 3500, "same-session residuals at candidate A's angle"),
        probe_block("P4A3-probe-1.348-interleaved", THETA_B, 3500, "same-session residuals at candidate B's angle"),
        P4Block("P4A4-transfer", "transfer", 2000, "population-transfer diagnostic and leakage witness",
                thetas=(THETA_A, THETA_B)),
    ),
    "M": (
        P4Block("P4M1-decision-primary", "decision", 12000,
                "minimal primary test: depths 1 and 4, native and CZ, all pairs", layers=(1, 4)),
        P4Block("P4M2-transfer-leakage", "transfer", 1000, "minimal transfer and leakage witness",
                thetas=(THETA_A, THETA_B)),
    ),
    "B": (
        P4Block("P4B1-decision-depth-replicate", "decision", 12000, "cross-account replication of P4A1"),
        P4Block("P4B2-transfer-replicate", "transfer", 2000, "cross-account replication of P4A4",
                thetas=(THETA_A, THETA_B)),
        probe_block("P4B3-probe-pi16-interleaved", THETA_A, 1000, "replicate residuals at angle A"),
        probe_block("P4B4-probe-1.348-interleaved", THETA_B, 1000, "replicate residuals at angle B"),
        probe_block("P4B5-probe-pi8-interleaved", pi / 8, 1000, "chip map with interleaved reference at pi/8"),
        probe_block("P4B6-probe-0.612-interleaved", 0.6118624420100085, 1000,
                    "chip map with interleaved reference at 0.6119"),
    ),
}


def decision_specs(layers: tuple[int, ...] = DEPTHS) -> tuple[dict, ...]:
    out = []
    for p in layers:
        for which, theta, beta in (("A", THETA_A, BETA_A), ("B", THETA_B, BETA_B)):
            for native in (True, False):
                out.append({"type": "decision", "instance_id": "path-2q-deep", "layers": p, "candidate": which,
                            "theta": theta, "beta": beta,
                            "implementation": "native-rzz" if native else "cz-decomposed"})
    return tuple(out)


def transfer_specs(thetas) -> tuple[dict, ...]:
    """Prepared states under k RZZ or delay, each read with and without a final X on both qubits.

    The final-X variant enables the readout-level leakage witness of
    theory/leakage_witness.md.
    """
    out = []
    for prepared in ("01", "10", "11"):  # string "q1q0": rightmost character is logical qubit 0 (pair[0])
        for k in KS_TRANSFER:
            for final_x in (False, True):
                for theta in thetas:
                    out.append({"type": "transfer", "prepared": prepared, "k": k, "kind": "rzz", "theta": theta,
                                "final_x": final_x})
                out.append({"type": "transfer", "prepared": prepared, "k": k, "kind": "delay", "theta": None,
                            "final_x": final_x})
    return tuple(out)
