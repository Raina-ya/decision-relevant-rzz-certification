# YOUSUF2026 reading note

Reading status: relevant sections read (Sections 1--7 and Appendices A--B in
the arXiv HTML/PDF version, accessed 2026-11-27).

- Problem: distinguish a changed/faulty NISQ program from ordinary backend and
  finite-shot variation when a trusted reference version is available.
- Method: repeated same-backend reference executions define a self-baseline;
  a parametric bootstrap estimates the null quantile of Jensen--Shannon
  divergence. A homogeneity test checks the calibration window and a two-run
  sentinel triggers recalibration under drift.
- Error/power claims: the threshold has a nominal false-positive level and a
  noncentral chi-square approximation predicts detection power and shot cost.
  The paper explicitly reports approximate rather than exact control in sparse
  regimes and separates calibration data from evaluation runs.
- Evidence: simulation, device-noise snapshots and an IBM Heron evaluation are
  reported. Mutation labels are established with noiseless statevector
  simulation before noisy execution; the three classes describe program
  semantics/noise, not harmless versus harmful gate residuals.
- Boundaries: it assumes a trusted reference program and calibration-window
  stationarity. It tests output-distribution equivalence, not an intrinsic gate
  parameter, a decision-induced indifference region, or a simultaneous
  fixed-budget gate certificate.
- Relation to Ch4: prior art for noise-aware level setting, power assessment,
  drift invalidation and a three-class operational taxonomy. Ch4 must narrow
  C2/C5 to its gate-residual-to-downstream-decision projection and exact stated
  finite-sample guarantee; generic claims about controlled false positives or
  abstention under hardware noise are no longer defensible.

