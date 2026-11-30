# A readout-level leakage witness without pulse access

Status: [theory, draft]. Closes part of assumption A2 (visibility) of model M1
(`theory/control_flip_robustness.md`) using only computational-basis readout.

## Setting

A qubit prepared in |1> undergoes k native RZZ gates (or an equal-duration
delay). Afterwards it is in |1>, |0> or a non-computational level |2> with
probabilities 1 - d - L, d and L. Readout assigns "1" with probability
1 - e1 to |1>, e0 to |0>, and r to |2>. Two circuit variants are measured:
without and with a final X (0-1 transition) before readout. Assumption L1:
the final X exchanges |0> and |1> and leaves |2> in |2> (it is off resonant
for the 1-2 transition). Assumption L2: r > 1/2 (|2> is more often assigned
"1" than "0", typical for a two-state discriminator on transmons).

## Lemma LW.1

Let P1 and P1X be the probabilities of reading "1" without and with the final
X, and S0 = (1 - e1) + e0 the same sum for the readout-calibration states |1>
and |0>. Then

    S = P1 + P1X = (1 - L)(1 - e1 + e0) + 2 L r,
    S - S0 = L (2 r - 1 + e1 - e0).

Proof: P1 = (1-d-L)(1-e1) + d e0 + L r and P1X = (1-d-L) e0 + d (1-e1) + L r;
add and collect. The decay probability d cancels exactly.

## Consequences

- Under L1 and L2 (and small readout error, e1 - e0 > -(2r - 1)), S - S0 > 0
  if and only if L > 0, so a one-sided test of S - S0 > 0 with Hoeffding
  intervals is a witness of leakage; a confidence bound on S - S0 divided by
  a lower bound on (2r - 1 + e1 - e0) bounds L.
- Comparing the native-RZZ and delay variants at equal k separates
  gate-associated leakage from idle leakage.
- A null result is not proof of A2: r close to 1/2 makes the witness blind.

## Use in HW-P4

The transfer block measures every prepared state under k native RZZ or an
equal delay, with and without a final X on both qubits of every pair, plus the
four readout-calibration states. `analysis/hardware/analyze_hw_p4.py`
computes S - S0 per qubit, k and kind. If gate-associated leakage is not
detected on a pair, the M1 column is reported for that pair with "leakage
witness negative (assumes L1, L2)"; otherwise M1 is not used for that pair.
