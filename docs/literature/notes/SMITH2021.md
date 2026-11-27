# SMITH2021 reading note

Reading status: relevant sections read (Sections I, II.1--II.2 and III).

- Model: computational-basis readout is a classical response matrix that may be
  biased and correlated across qubits.
- Method: randomly apply X masks before measurement and undo them in classical
  post-processing. Averaging makes the response matrix translation invariant,
  reducing its parameter count from order `2^(2n)` to order `2^n` without an
  independence assumption.
- Evidence/boundary: analytic structure plus simulations and measured response
  matrices support calibration savings. Physical X gates add their own errors,
  and mitigation still requires calibration and matrix inversion/optimization.
- Relation to Ch4: close prior art for symmetrizing measurement bias. Virtual-Z
  analysis-phase cycling is not the same operation and cannot inherit BFA's
  guarantees without a derivation for the actual observable/channel.

