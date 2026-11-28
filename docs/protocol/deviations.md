# Protocol deviations

| Date | Run | Deviation | Class | Handling |
|---|---|---|---|---|
| 2026-11-27 | HW-P2 A | A3-grid skipped by the 420 s cap | minor | run later with --only A3-grid |
| 2026-11-27 | HW-P2 | Added T1 reference blocks A7/B5 after seeing A's Z-conservation triggers | minor, result-informed | Amendment 1; existing verdict rule unchanged |

## HW-P3 (2026-11-27)

| # | Deviation | When | Why | Effect on claims |
|---|---|---|---|---|
| P3-D1 | Block P3B3 (chip-wide control-|1> delay reference) added after the four probe blocks were analyzed | 07:06 UTC, after P3A1-P3B2 | Z conservation triggered on about 60% of pairs; HW-P2 had shown part of such triggers can be idle relaxation | P3B3 analyses are result-informed sensitivity analyses; the prespecified absolute OD11 stays primary |
| P3-D2 | P3B3 shots set to 1500, then 1000, then 2200 before submission | 14:59-15:04 +08:00 | owner quota decisions; only the 2200-shot version ran | none on validity; approval re-issued for each version |
| P3-D3 | P3B3 metadata carries theta = 0.6119 as a placeholder | design | delay circuits contain no RZZ; their duration is k times one angle-independent RZZ duration | an early analysis matched on that label (588 rows); the all-angle analysis (2352 rows) supersedes it, with identical per-row excesses at 0.6119 |
| P3-D4 | Delay reference acquired 18-28 min after the probe blocks, not interleaved | execution order | added after the probe results | drift between reference and probes possible; stated in report and manuscript |
