# Robustness of the probe certificate to control-state flips (model M1)

Status: [theory, draft]. Motivated by HW-P3 Amendment 1, where control-|1>
flips exceeded the delay reference on most pairs and the prespecified OD11
policy turned most raw harmless verdicts into "inconclusive
(model-inadequate)". This note gives a weaker model under which the probe
phase sets remain valid after a computable widening, so a certificate can be
issued conditionally on an explicitly stated and partly testable assumption
instead of being withheld.

## Model M1

M1 = M0 for the coherent part of each native gate, plus control-state changes
during the k-gate sequence that are

- (A1) **irreversible**: once the control has left its prepared
  computational state it does not return before readout, and
- (A2) **visible**: a control that has left its prepared state is read in the
  other computational state, up to the readout misassignment already included
  in the measured flip rate.

Relaxation |1> -> |0> with negligible re-excitation satisfies A1 and A2.
Coherent exchange (XY) violates A1 (population oscillates back); leakage to
non-computational levels can violate A2 (|2> often reads as 1). Neither the
timing nor the cause of a flip needs to be known.

## Lemma M1.1 (phase bias from flip histories)

Fix control branch c, depth k and analysis frame. Let h range over control
histories during the sequence, h = 0 the history without a change, and let
P_any = P(h != 0). Conditional on h the target's equatorial coherence is
z_h = V_h exp(i Phi_h) with |V_h| <= V_0, where z_0 = V_0 exp(i k phi_c) is the
M0 coherence. The measured coherence is the mixture z = sum_h P(h) z_h, so

    z / z_0 - 1 = -P_any + sum_{h != 0} P(h) z_h / z_0,   |z / z_0 - 1| <= 2 P_any.

If 2 P_any < 1, then |arg z - k phi_c| <= arcsin(2 P_any) (a disk of radius
r < 1 around 1 subtends half-angle arcsin r).

## Lemma M1.2 (observable bound on P_any)

Under A1 and A2, P_any equals the probability that the control is read outside
its prepared state, minus readout misassignment. Hence the measured control
flip rate F_k at depth k is an upper bound for P_any, and a one-sided
Hoeffding upper limit F_k^U at level alpha_k is a valid upper confidence bound.

## Theorem M1.3 (widened phase sets)

Replace the radius r_k of every control-branch circular phase set at depth k by

    r_k + arcsin(min(1, 2 F_k^U))      (full circle if 2 F_k^U >= 1),

allocate alpha_k inside the existing Bonferroni budget, and run the unchanged
unwrapping, M0 interval arithmetic and decision projection. Then, under M1 and
on the event that all phase sets and all flip upper limits cover, the unwrapped
slope intervals contain the M0 slopes of the coherent part, and Theorem 1
(directional error control) holds with the enlarged union bound.

Proof sketch: Lemma M1.1 bounds the deviation of the true measured phase from
the M0 phase; Lemma M1.2 makes the bound observable; the widened sets therefore
contain the M0 phase whenever the original sets contain the measured phase.
The rest of the chain is unchanged.

Per gate the widening is about arcsin(2 F_k^U) / k, i.e. roughly 2 F_k / k:
first order in the per-gate flip probability and not growing with k at fixed
per-gate rate.

## Hardware consequence (HW-P3, post-hoc)

Applying the widening to the HW-P3 probe data (k <= 32) with the same alpha:

- 194 of 196 (pair, angle) boxes remain identified; median epsilon half-width
  0.0175 rad versus about 0.012 under M0.
- path-2q: 45 harmless, 3 inconclusive, 1 not evaluable (OD11 absolute: 17
  harmless, 31 model-inadequate).
- path-2q-sign: 44 harmless, 4 inconclusive, 1 not evaluable (OD11 absolute:
  18 harmless, 30 model-inadequate).

[hardware-locked, exploratory pilot HW-P3; post-hoc analysis under M1]

## Testability of A1 and A2

- Coherent exchange predicts small-k flip growth proportional to k^2; the
  HW-P3 probe-minus-delay excess grows with a median log-log slope of 0.6
  (IQR 0.28-0.85) over k = 4..32, closer to incoherent per-gate transfer than
  to coherent exchange. This is consistency, not proof.
- The HW-P4 population-transfer block (|01>, |10>, |11> under k native gates
  or equal delay) tests exchange directly (|01> <-> |10> in excess of delay).
- Leakage is not resolved by computational-basis readout; A2 remains an
  assumption, and a leakage-sensitive diagnostic would be needed to close it.

## Policy implication (proposed OD11 v2)

Report three verdict columns: M0 (OD11 absolute, prespecified), M1 (widened,
conditional on A1 and A2), and the raw rule. A certificate that is harmless
only under M1 is stated as "harmless under M1 (irreversible, visible control
flips)". The choice of primary column for a confirmatory run is recorded in
docs/decisions before G4.
