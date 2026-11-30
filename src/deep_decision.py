"""Exact layer-repeated QAOA MaxCut decisions with angle-local residuals.

A depth-p candidate repeats the same cost and mixer layer p times. Because the
residual model is angle-local (one residual per requested native angle), the
same residual acts in every layer, so coherent error accumulates with depth
while the ideal ordering of the two candidates may change with p.
[exact for the stated model; theory, draft for the projection bound]
"""

from __future__ import annotations

from cmath import exp
from itertools import product
from math import isfinite

from src.decision import Candidate, EdgeError, MaxCutInstance, _apply_rx_layer, _z


def expected_cut_repeated(instance: MaxCutInstance, candidate: Candidate, layers: int,
                          errors: tuple[EdgeError, ...] | None = None) -> float:
    """Exact expected cut of `layers` repetitions of the candidate's p=1 layer [exact]."""
    if layers < 1:
        raise ValueError("layers must be >= 1")
    if len(candidate.rzz_angles) != len(instance.edges):
        raise ValueError("one RZZ angle is required per edge")
    errors = errors or tuple(EdgeError() for _ in instance.edges)
    if len(errors) != len(instance.edges) or not isfinite(candidate.beta):
        raise ValueError("invalid errors or beta")
    dimension = 1 << instance.qubits
    phases = []
    for index in range(dimension):
        generator = 0.0
        for (left, right), theta, error in zip(instance.edges, candidate.rzz_angles, errors):
            zl, zr = _z(index, left), _z(index, right)
            generator += (theta + error.epsilon) * zl * zr + error.local_left * zl + error.local_right * zr
        phases.append(exp(-0.5j * generator))
    state = [complex(dimension ** -0.5)] * dimension
    for _ in range(layers):
        state = [amplitude * phase for amplitude, phase in zip(state, phases)]
        _apply_rx_layer(state, instance.qubits, candidate.beta)
    value = 0.0
    for index, amplitude in enumerate(state):
        value += abs(amplitude) ** 2 * sum(((index >> a) & 1) != ((index >> b) & 1) for a, b in instance.edges)
    return value


def ideal_gap_repeated(instance, first, second, layers: int) -> float:
    return expected_cut_repeated(instance, first, layers) - expected_cut_repeated(instance, second, layers)


def signed_gap_repeated(instance, first, second, layers, first_errors, second_errors) -> float:
    """Gap oriented by the ideal depth-`layers` ordering [exact]."""
    ideal = ideal_gap_repeated(instance, first, second, layers)
    if ideal == 0.0:
        raise ValueError("the ideal decision must not be tied at this depth")
    sign = 1.0 if ideal > 0 else -1.0
    return sign * (expected_cut_repeated(instance, first, layers, first_errors)
                   - expected_cut_repeated(instance, second, layers, second_errors))


def _range_repeated(instance, candidate, layers, centers, radii, points, lipschitz="edges"):
    """Certified [min, max] of the expected cut over a residual box (grid + Lipschitz remainder).

    Each residual coordinate enters every layer once through exp(-i x P / 2),
    |P| = 1, so the expectation is (layers * |E|)-Lipschitz per coordinate.
    """
    axes = []
    half_steps = 0.0
    for center, radius in zip(centers, radii):
        for c, r in ((center.epsilon, radius.epsilon), (center.local_left, radius.local_left),
                     (center.local_right, radius.local_right)):
            if r == 0.0 or points == 1:
                axes.append((c,))
            else:
                step = 2 * r / (points - 1)
                axes.append(tuple(c - r + i * step for i in range(points)))
                half_steps += step / 2
    values = []
    for coords in product(*axes):
        errs = tuple(EdgeError(*coords[3 * e:3 * e + 3]) for e in range(len(instance.edges)))
        values.append(expected_cut_repeated(instance, candidate, layers, errs))
    from src.certify import cut_spread
    constant = cut_spread(instance) if lipschitz == "spread" else float(len(instance.edges))
    remainder = layers * constant * half_steps
    return min(values) - remainder, max(values) + remainder


def gamma_interval_repeated(instance, first, second, layers, first_centers, first_radii,
                            second_centers, second_radii, points: int = 5,
                            lipschitz: str = "edges") -> tuple[float, float]:
    """Interval for the oriented depth-`layers` gap over both candidates' residual boxes [theory, draft]."""
    sign = 1.0 if ideal_gap_repeated(instance, first, second, layers) > 0 else -1.0
    lo1, hi1 = _range_repeated(instance, first, layers, first_centers, first_radii, points, lipschitz)
    lo2, hi2 = _range_repeated(instance, second, layers, second_centers, second_radii, points, lipschitz)
    if sign > 0:
        return lo1 - hi2, hi1 - lo2
    return lo2 - hi1, hi2 - lo1
