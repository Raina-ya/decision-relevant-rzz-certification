# OD11 v2: three verdict columns and a fixed diagnostic level

Status: decided for development and for the design of the confirmatory
protocol (G4); HW-P2 and HW-P3 keep OD11 v1 (absolute Z-conservation
threshold) as their prespecified primary column. Decision maker: Claude
(agent) under the owner's delegation of 2026-11-30 11:09 +08:00.

## Context

- HW-P3 Amendment 1: gate-associated control-|1> flips exceed an
  elapsed-time-matched delay reference on 33 of 49 pairs (family-wise), so
  OD11 v1 turns most raw harmless verdicts into "model-inadequate".
- `theory/control_flip_robustness.md` (model M1): if control changes are
  irreversible and visible (A1, A2), widening every control-branch phase set
  by arcsin(2 F_k^U) keeps the certificate valid. On HW-P3 this gives 45/44
  harmless pairs (path-2q / path-2q-sign) instead of 17/18.
- Chip-wide Bonferroni over 49 pairs (alpha 0.05/49 per pair) costs M1 only
  1-2 harmless pairs (43/43), but it made OD11 v1 *less* strict (27/28
  harmless), because the Z-conservation test inherited the smaller alpha.

## Decision

1. Every certificate report carries three columns: raw rule; M0 + OD11
   diagnostics; M1 widened certificate. No column replaces another.
2. A verdict that is harmless only under M1 is written "harmless under M1
   (irreversible, visible control flips)"; leakage is named as untested
   unless a leakage-sensitive diagnostic passed.
3. The model-adequacy diagnostics keep a fixed per-pair level (alpha_diag =
   0.05 split across families and depths) regardless of the number of pairs
   in a chip-level claim. Multiplicity corrections apply to the
   certificate intervals only, so enlarging the claim never weakens the
   model check.
4. The primary column for a confirmatory run (G4) is M1 if, and only if, the
   HW-P4 population-transfer diagnostic shows no exchange-like |01> <-> |10>
   transfer in excess of the delay on the pairs to be certified; otherwise M0.
   This rule is fixed now, before the HW-P4 results are seen.

## Consequences

- Chapter claims about chip-wide harmlessness must name the model column.
- `analyze_probe_records(..., flip_widening=True)` in
  `analysis/hardware/analyze_hw_p2.py` implements the widening;
  `analysis/hardware/m1_certificates_hw_p3.py` produces the four HW-P3 columns
  (`results/hw_p3/m1_certificates.json`); `tests/test_m1_robustness.py`
  checks Lemma M1.1 numerically and that M1 boxes contain M0 boxes.
