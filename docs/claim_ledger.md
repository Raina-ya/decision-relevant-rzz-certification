# Claim ledger

Status: unlocked development ledger. A claim may appear in a draft only at or
below the evidence level recorded here. Gate passage requires a separate audit.

| ID | Draft claim | Evidence label | Authoritative evidence | Current boundary |
|---|---|---|---|---|
| C-M0 | Every diagonal two-qubit coherent unitary, modulo global phase, has a ZI/IZ/ZZ representation | `[theory, draft]` | `theory/identifiability.md`; `tests/test_simulate.py` | excludes non-diagonal, leakage, non-Markovian and contextual error |
| C-ID | Control-state differencing identifies epsilon; matched delay and role swap separate local phases under M0 | `[theory, draft]` + `[exact]` checks | `theory/identifiability.md`; `tests/test_model.py` | fixed angle; assumes the stated probe law and unambiguous branches |
| C-RULE | A uniformly covering gamma interval yields directional false-claim probability at most alpha | `[theory, draft]` | `theory/three_outcome_rule.md`; `src/certify.py`; `tests/test_certify.py` | inherits all interval/model assumptions; says nothing about inconclusive probability |
| C-LOWER | Every named harmless/unsafe Bernoulli pair obeys the two-point Bretagnolle-Huber necessary sample bound | `[theory, draft]` | `theory/decision_cost_lower_bound.md`; `analysis/power/power.py`; `tests/test_power.py` | necessary, pair-specific, iid; not a matching N-star characterization |
| C-C7 | Equal average gate fidelity can coexist with opposite downstream decisions on named development instances | `[exact, development]` | `theory/average_metric_insufficiency.md`; `analysis/tolerance/average_metric_development.json`; `tests/test_average_metric.py` | named 3q/4q and sign-sensitive witnesses; not a universal hardware claim |
| C-GRID | Tensor-grid evaluation plus a Lipschitz cell remainder gives a valid decision-gap interval over the full residual box | `[theory, draft]` + `[exact]` checks | `src/certify.py`; `theory/three_outcome_rule.md`; `tests/test_certify.py`; `tests/test_per_candidate.py` | inherits the simultaneous input-box guarantee; reported tightening is empirical on stored development/pilot boxes |
| C-G25 | The implemented diagnostics control false triggers conservatively under the named M0 simulation | `[sim, development]` | `analysis/diagnostics/development_calibration.json`; `development_calibration.md` | 2,000 trials/scenario; visibility power is weak for small curvature; not independently audited |
| C-G3 | The one-edge two-angle certificate becomes informative between 2,000 and 4,000 shots/phase for named alternatives | `[sim, development]` | `analysis/simulation/g3_development_grid.json`; `analysis/power/g3_development_report.md` | unlocked instance; shared truth across angles; excludes diagnostics, drift and overhead |
| C-G0 | Fractional RZZ was exposed and all submitted HW-P2 circuits passed stored ISA checks on `ibm_marrakesh` | `[hardware-locked, exploratory pilot HW-P2]` | `results/hw_p2/HW-P2_report.md`; raw HW-P2 blocks | one backend snapshot and selected pairs; not formal G0 closure |
| C-HWP2 | All three prespecified HW-P2 pilot certificates were inconclusive because model inadequacy triggered | `[hardware-locked, exploratory pilot HW-P2]` | `results/hw_p2/HW-P2_report.md`; `results/hw_p2/certificates_raw.json` | exploratory, with a result-informed T1 amendment disclosed separately |
| C-HWP2-DIRECT | Eight stored direct decision comparisons preserved the ideal ordering for native-RZZ and CZ-decomposed circuits | `[hardware-locked, exploratory pilot HW-P2]` | `results/hw_p2/HW-P2_report.md`; `results/hw_p2/A/A5-decision-circuits-2q.json`; `results/hw_p2/B/B3-decision-circuits-3q.json` | operational check with all noise; not a residual certificate or general native-versus-decomposed comparison |
| C-HWP3 | HW-P3 identified 195/196 pair-angle boxes and observed heterogeneous angle-dependent residual patterns across 49 parallel pairs | `[hardware-locked, exploratory pilot HW-P3]` | `results/hw_p3/HW-P3_report.md`; raw HW-P3 blocks; `certificate_map.json` | per-box alpha is not a chip-level multiplicity rule; no crosstalk mechanism claimed |
| C-HWP3-MAP | The HW-P3 raw map contains no harmful pair, but the prespecified absolute OD11 diagnostic converts most raw harmless verdicts to model-inadequate | `[hardware-locked, exploratory pilot HW-P3]` | `results/hw_p3/HW-P3_report.md`; `results/hw_p3/certificate_map.json` | per-pair exploratory map; one path-2q pair not evaluable; no chip-level guarantee |
| C-HWP3-T1 | A result-informed delay-reference amendment (elapsed-time matched at every angle; delay circuits are angle-independent) found family-wise-adjusted control-flip excess above 0.02 in 167/2352 rows across 33/49 pairs, at all four angles and increasing with k (54/588 when restricted to the theta = 0.6119 metadata label with a 588-row Bonferroni denominator) | `[hardware-locked, exploratory pilot HW-P3; result-informed amendment]` | `results/hw_p3/B/P3B3-parallel-t1-reference.json`; `results/hw_p3/t1_excess_familywise_all_angles.json`; `results/hw_p3/t1_excess_analysis.json` | reference acquired 18-28 min after the probes (not time-interleaved); threshold chosen post hoc; cannot establish a mechanism; a broader unadjusted sensitivity analysis is retained separately |
| C-HWP3-T1-SENS | A broader post-hoc screen found positive control-flip excess in 455/2352 cells across 43/49 pairs, with median excess increasing from 0.002 at k=1 to 0.024 at k=32 | `[hardware-locked, exploratory pilot HW-P3; post-hoc analysis]` | `results/hw_p3/HW-P3_report.md`; `results/hw_p3/t1_excess.json` | reuses one reference angle for other angles, is not family-wise, and may include 18-28 minute drift |
| C-NOVEL | The combined decision-induced, finite-sample, native-fractional-RZZ contribution remains a candidate gap | `[literature, preliminary]` | `docs/literature/gap_map.md`; `novelty_memo.md` | G1 open; no definitive novelty claim allowed |

## Prohibited upgrades

- Do not rewrite exploratory HW-P2 evidence as confirmatory G5 evidence.
- Do not rewrite a non-triggered diagnostic as model validation.
- Do not report Monte Carlo coverage as a theorem or hardware frequency.
- Do not call the development instances, thresholds or budgets prespecified
  beyond their named development/pilot scope.
- Do not claim G1, G2, G2.5 or G3 passed without a separate gate record.
