# PROCTOR2022CAP reading note

Reading status: relevant sections read (main-text framework, capability regions,
mirror-circuit construction and application-oriented benchmark results).

- Goal: test which circuit classes a processor can run successfully, rather
  than compressing performance into one device-wide number.
- Method: scalable mirror circuits have efficiently computable ideal outputs;
  circuit shape, width and depth define capability regions and can be tailored
  toward structures resembling applications.
- Evidence: experiments across twelve processors show that structured and
  disordered circuits can fail at substantially different sizes, so random
  circuit metrics need not predict structured-program performance.
- Boundary: mirror-circuit success remains a proxy for a circuit class, not a
  certificate for one downstream optimization decision or a parameter estimate.
- Relation to Ch4: overlaps application-oriented benchmarking and narrows C5.
  Ch4's defensible distinction is the explicit decision tolerance and
  three-outcome finite-sample rule for selected fractional-RZZ instances.

