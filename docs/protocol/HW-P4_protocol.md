# HW-P4 protocol: depth-resolved decision test with a prespecified flip prediction

Status: exploratory pilot (not G5). Written, with its analysis script and
predictions, before any HW-P4 run. Evidence label of all outputs:
[hardware-locked, exploratory pilot HW-P4].

## Question

Does a decision-relevant prediction made from measured angle-local residuals
anticipate which pairs and depths actually reverse a downstream decision on
hardware, and does a twirl-free CZ decomposition of the same decision keep the
ideal order?

## Decision `path-2q-deep`

Two-qubit, one-edge MaxCut, layer-repeated QAOA: candidate A repeats
(RZZ(pi/16), RX(2 * 0.25)), candidate B repeats (RZZ(1.348), RX(2 * -1.25)),
depth p = 1..5. Ideal oriented gaps: 0.386, 0.097, 0.292, 0.152, 0.463;
margin = |ideal| / 2 per depth. Chosen by a search over the four HW-P3 angles
and a beta grid for a decision whose depth-4 order reverses under the HW-P3
residual centers of pair (151, 152) (+0.168 at pi/16, -0.174 at 1.348) while
remaining preserved elsewhere. The selection used HW-P3 data; it is therefore
a targeted prediction, not a random-instance test.

## Prespecified predictions (`results/hw_p4/predictions_from_hw_p3.json`)

- Point predictions: the only reversal among 49 pairs x 5 depths is
  (151, 152) at p = 4 (point gamma -0.139, ideal +0.152).
- Certified intervals from the HW-P3 boxes: harmless on 45 pairs at p = 1,
  inconclusive on all pairs for p >= 2. The layer Lipschitz remainder grows
  linearly with p, so the residual precision needed for a certificate grows
  linearly with depth.

## Hypotheses and tests (`analysis/hardware/analyze_hw_p4.py`)

- H1 (primary): (151, 152), p = 4, native RZZ: measured oriented gap interval
  entirely below 0 ("reversed").
- H1-control: (151, 152), p = 4, CZ-decomposed: "preserved".
- H2: agreement of determined native outcomes with HW-P3 point predictions
  over all (pair, depth); reported as counts, no threshold.
- Same-session predictions from the P4 probe blocks are reported as a
  secondary analysis; residual drift since HW-P3 (three days) can change
  (151, 152) and would be reported, not used to re-target H1.
- Incoherent noise shrinks measured gaps toward 0 but does not change their
  sign; an "undetermined" H1 outcome is reported as such.

## Blocks

Account A (cap 560 QPU s): P4A1 decision depth scan (24 circuits x 20000
shots), P4A2/P4A3 probes at pi/16 and 1.348 with the control-|1> delay
reference interleaved in the same job (212 circuits x 1500), P4A4
population-transfer diagnostic (40 x 2000), P4A5/P4A6 interleaved probes at
pi/8 and 0.6119 (212 x 1000). Account B: replication of the decision and
transfer blocks, then the two decision-angle probes at 1000 shots.
All blocks run on the 49 HW-P3 pairs in parallel (98 qubits); dynamical
decoupling and twirling off; the runner checks native-RZZ availability on
every pair and the exact RZZ count per pair in every ISA circuit.

## Population-transfer diagnostic

States |01>, |10>, |11> (rightmost character = pair[0]); k in {1, 4, 16, 64}
native RZZ at pi/16 or 1.348, or an equal-duration delay. Exchange-like
transfer appears as |01> <-> |10> in excess of the delay; relaxation as |00>;
leakage to non-computational states reads mostly as 1 and is not
separately resolved (possible cause, not tested, if seen).
