# RUSSO2020 reading note

Reading status: relevant sections read (Sections II--V and Appendices A--C).

- Question: can an RPE data set reveal the generation after which its estimate
  should no longer be trusted when the robustness assumptions are unknown?
- Method: seven inter-generation or inter-sequence consistency criteria compare
  candidate-angle sets, historical estimates, probabilities, or two repetition
  schedules. The protocol itself remains sine/cosine sampling with branch
  selection across increasing powers.
- Evidence: simulations use depolarizing, dephasing and amplitude-damping
  models. Angular-historical and intersequence checks are closest to the actual
  failure point in the studied settings; the probability-historical check is
  deliberately conservative.
- Boundary: these are model/self-consistency diagnostics, not a proof that the
  estimated angle is correct. Some criteria can be automatically satisfied for
  common doubling schedules, and performance evidence is simulation-specific.
- Relation to Ch4: directly overlaps the idea of detecting repeated-power model
  failure. Ch4 must distinguish its simultaneous finite-shot diagnostic from
  these RPE checks and must abstain after a trigger.

