# WAUDBYSMITH2024 reading note

Reading status: relevant sections read (Sections 1--4 and Appendix C).

- Problem: fixed-time intervals and time-uniform confidence sequences for the
  mean of bounded observations, with and without replacement.
- Method: invert sequential composite-null tests built from nonnegative betting
  martingales; predictable, hedged bets adapt to variance and asymmetry. Ville's
  inequality supplies validity under arbitrary stopping.
- Evidence/boundary: simulations compare widths with Hoeffding and empirical
  Bernstein methods. Validity assumes bounded data and the stated conditional
  mean/martingale structure; tighter empirical widths are not universal
  dominance for every distribution or finite sample.
- Relation to Ch4: supplies a candidate efficiency upgrade and a future
  sequential certificate. It is not used by the current fixed-budget Hoeffding
  implementation, so present coverage claims must remain tied to that method.

