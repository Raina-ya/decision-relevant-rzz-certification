# KUENG2016 reading note

Reading status: relevant sections read (main sections on diamond distance,
calibration/dephasing, unitary errors, the general inequality and conclusion).

- Question: how can experimentally accessible average error rates be related to
  worst-case error measures used in fault-tolerance thresholds?
- Result: for coherent/unitary errors, worst-case error can scale as the square
  root of average infidelity, whereas stochastic Pauli-like errors can show
  linear scaling. General dimension-dependent fidelity/diamond bounds are also
  given.
- Assumptions/boundary: the conclusions concern channel metrics and threshold
  comparisons, not a selected circuit decision. Diamond distance is not directly
  measured by RB and the paper does not provide an RZZ-specific estimator.
- Relation to Ch4: justifies why an angle-averaged fidelity alone cannot certify
  a downstream decision, but does not itself prove that a particular decision
  fails or remains invariant.

