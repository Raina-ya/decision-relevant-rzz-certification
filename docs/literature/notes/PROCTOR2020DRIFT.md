# PROCTOR2020DRIFT reading note

Reading status: relevant sections read (Introduction, Results, Appendix A and
Appendix C experiment-design sections).

- Data/design: circuits are rastered so each circuit yields a time-ordered
  binary clickstream rather than only an aggregate count.
- Method: Fourier-domain power statistics test stability, identify frequencies,
  reconstruct probability trajectories, and optionally fit time-varying model
  parameters. Multiple spectra require explicit hypothesis-test correction.
- Evidence: simulations and trapped-ion Ramsey/GST experiments demonstrate
  detection, source localization, compensation and a post-intervention check.
- Boundary: aggregate job counts cannot reconstruct these trajectories; the
  method relies on retained ordering and a frequency-sparse representation.
- Relation to Ch4: supports randomized/rastered collection and drift warnings.
  It also means Ch4 must not claim a full spectral drift test from backend data
  that preserve only block-level aggregates.

