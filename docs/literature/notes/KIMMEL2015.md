# KIMMEL2015 reading note

Reading status: relevant sections read (Sections I--V and the 2021 erratum
printed with the arXiv version).

- Question/model: estimate amplitude and off-resonance errors in a universal
  single-qubit gate set using repeated coherent sequences, with imperfect SPAM
  represented as bounded additive errors in sine/cosine probabilities.
- Estimator/design: two quadratures and exponentially increasing repetition
  counts; `atan2` supplies a wrapped phase estimate and earlier generations
  resolve its branch.
- Guarantee: the stated robustness threshold is an additive probability error
  below `1/sqrt(8)` and the intended resource scaling is Heisenberg-like until
  coherence or model error breaks that condition.
- Important correction: the arXiv erratum says the original Section V.1 error
  event used the wrong angular cutoff. Later analyses preserve the main scaling
  claim with different constants; the original constants must not be reused.
- Relation to Ch4: this is prior art for repeated-power, two-quadrature phase
  estimation, but not for fractional RZZ separation from idle detuning or a
  fixed-budget decision certificate. Its threshold assumption motivates an
  explicit model-inadequacy diagnostic rather than an unconditional estimate.

