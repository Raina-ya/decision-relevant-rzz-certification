# VANDENBERG2022TREX reading note

Reading status: relevant sections read (Sections II--IV and VI).

- Method: random Pauli-X masks twirl an arbitrary classical readout map. For a
  chosen Pauli expectation, the twirled channel contributes one multiplicative
  factor estimated by a separate zero-state calibration; the mitigated estimate
  is a ratio of experiment and calibration averages.
- Guarantee/cost: the method is model-free with respect to the readout map, but
  weak noise is needed to avoid a large variance/sampling overhead when the
  calibration factor is small.
- Boundary: the guarantee is for Pauli expectation values with matched twirling
  and calibration. It does not automatically cover an `atan2` phase estimator,
  drift between calibration and data, or gate-induced leakage.
- Relation to Ch4: this is the closest multiplicative-readout precedent. Ch4
  must derive any scale cancellation explicitly and retain amplitude/model
  diagnostics rather than call the estimator generically readout-robust.

