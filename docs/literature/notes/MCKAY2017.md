# MCKAY2017 reading note

Reading status: relevant sections read (Sections I, II, V and VI).

- Result: a virtual Z rotation is implemented by updating the phase reference
  for subsequent microwave drives, so it has zero pulse duration and is treated
  as essentially perfect relative to physical rotations.
- Evidence: single-qubit randomized benchmarking compares an XY basis with an
  HZ basis and interleaved benchmarking tests a virtual S gate. The paper also
  shows how frame updates compensate coherent pulse errors.
- Multiqubit boundary: a frame update must be propagated into microwave-driven
  two-qubit interactions; for ZZ interactions, local Z terms commute and can be
  compensated afterwards. This is hardware-implementation dependent.
- Relation to Ch4: supports virtual-Z phase cycling and frame bookkeeping, but
  does not show that an IBM cloud implementation is literally error-free or
  that cycling removes arbitrary readout/SPAM effects.

