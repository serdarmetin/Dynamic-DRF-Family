# Experiment index

The [model document](../DPDRF-model.md) holds the sole current evaluation frame and roadmap. The comparison now includes DPDRF, non-resetting incremental DRF, and explicitly resetting DRF. The [25 November checkpoint](../docs/checkpoint-2026-11-25.md) and older reports retain their historical methods; they do not prescribe the current roadmap.

The original analytical core concerns plain PDRF with instantaneous computation. Later experiments explicitly add the extension/cutoff policy and finite scheduler computation. Raw traces, code and calibration are retained so these results remain distinguishable. New workload runs require explicit confirmation.

## Current comparative evidence

| Report | Question and scope | Recorded outcome |
|---|---|---|
| [First sweep batch](incremental-drf-pilot/sweep-batch-01/README.md) | Three reference demand spreads × three capacity scales × two replicate blocks; all three policies and zero/finite timing conditions. | 162 trials; 36 oracle checks. Fast-scale utilization crossover depends on spread and capacity; slower-scale resetting DRF retains higher utilization. Newcomer response and lower-end service remain distinct benefits. |
| [Three-policy timing comparison](incremental-drf-pilot/timing-nonreset-results/README.md) | Add non-resetting DRF at 1×/2×/4× capacities using the same two trace prefixes and saved timing costs. | Non-resetting DRF retains high utilization and zero scheduler-induced stops; DPDRF improves measured lower-end accumulated service. All six zero-time controls reproduce the original incremental implementation. |
| [Capacity-scaled timing pilot](incremental-drf-pilot/timing-capacity-results/README.md) | Fix demands/traces and vary initial k from 1.5 to 3 and 6; zero, one-second and one-minute timing mappings. | At the fast scale DPDRF overtakes the release-all resetting comparator's utilization at the tested 2×/4× settings; at the slower scale DRF retains higher utilization. Actual buffers change with capacity. |
| [Initial timing-aware pilot](incremental-drf-pilot/timing-aware-results/README.md) | Baseline k = 1.5; events continue during scheduler computation. | A single DRF fill is slightly faster at this small baseline, but repeated resetting costs controller time and utilization. No sustained event backlog is shown. |
| [Capacity-selection pilot](incremental-drf-pilot/capacity-sensitivity-results/README.md) | Four matched traces at initial k = 1.001, 1.5 and 1.999. | All near-minimum 1.001 runs fail early; 1.5 and 1.999 reach their horizons with similar utilization. Baseline 1.5 selected. |
| [Reserve trade-off regressions](incremental-drf-pilot/reserve-refinement-results/README.md) | Six reserve settings on four matched 100-unit traces. | Reserve is use-case dependent; retain separate utilization, controller CPU and start/stop curves. Remaining experiments use 7.5%; further reserve optimization is paused. |

![Initial operating-region map](incremental-drf-pilot/sweep-batch-01/utilization_regions.png)

The first batch has two independent replicate blocks; capacity and spread conditions are paired, not independent replications. Its report includes paired ranges, response-time cohorts, and actual residuals. The earlier three-policy report retains the accumulated-service curves for its fixed initial pool.

The current claim is a conditional trade-off. Resetting can improve low-end service over non-resetting DRF, while repeated release/refill may become expensive when allocation work is substantial relative to event intervals. DPDRF can avoid many such calculations and switches. This does not establish that iterative DRF inherently fails, that every interruptive DRF design has the same cost, or that DPDRF is universally temporally max-min fair.

## Settings and measures

The main experiments use two resources and declared integer demands. The baseline initial k is now 1.5; historical four-trace pilots use 1.999. Capacity ratios are calibrated by bisection and remain fixed per trajectory. The reference demand generator has center 0.5 and spread 0.15; actual dominant-share statistics are recorded after capacity calibration. These are synthetic controls, not calibrated production statistics.

The timing-aware comparisons reuse two 10-unit prefixes, with 200 initial users, Poisson rate 200/unit and exponential mean residence one unit. One-second and one-minute mappings scale both arrival intervals and sessions. Costs are calibrated Python prototype process times, not production hardware speed measurements. Task execution changes have zero modeled delay and are counted separately.

The current extension makes one ascending base-share pass, protects the 7.5% reserve against extension extras only, and uses the last successful extra's pre-extra share as the arrival cutoff. Base PDRF is not reduced if it leaves less than 7.5% residual. The relative departure trigger remains a greater-than-10% drop on every positive-reference resource. Floors follow multiplication by the unrounded target. Do not replace these settings with historical nearest-rounded or unreserved variants.

Utilization is integrated over all observed time, including filling and unfinished intervals. Primary accumulated-service percentiles weight completed users equally; duration-weighted session-average percentiles in older plots are a distinct statistic. Ordinary mean waiting includes zero waits among served users, with unserved departures counted separately. Initialization, external departures, direct admissions and scheduler-induced starts/stops are distinguished.

The capacity-selection experiment observed service-guarantee failures; the later timing pilots observed none. Censoring therefore remains important, and a full mean lifetime is not established by the latter runs. PDRF guarantee failure need not mean physical infeasibility of serving every user under another policy.

## Historical experiments

The table below preserves earlier results and their observation scopes. Its configurations and policy variants are not silently transferred into the current comparison.

| Report | Question and scope | Recorded outcome |
|---|---|---|
| [Capacity-to-buffer calibration](capacity-buffer-pilot/README.md) | Fixed 200-user demand set; 1,001 capacity settings from k = 1 to 2 | Residuals have task-rounding jumps; capacity is not a monotone proxy for buffer size. |
| [Original-policy dynamic pilot](low-buffer-recomputation-pilot/README.md) | 32 independent trajectories, each observed to time 100 | 33 recomputations; pooled utilization 75.95% / 69.71%; all lifetimes censored. |
| [Original run 0 extended](failure-time-extension/README.md) | Same trajectory and streams, extended under a 150-second execution limit | 192,088.869 simulated time units; 2 recomputations; utilization 61.72% / 56.84%; no observed failure. |
| [10% departure-trigger pilot](utilization-trigger-pilot/README.md) | Same initial state and streams as run 0, with an additional trigger; 140-second simulation budget | 46,307,328 events; 43,468 recomputations; utilization 85.62% / 78.46%; no observed failure. |
| [Matched fresh-PDRF pilot](matched-pdrf-pilot/README.md) | Four shared 100-time-unit trajectories; three policies, same workload and capacities | Current DPDRF 85.92% / 79.31% versus fresh PDRF 85.70% / 79.20%; 142 versus 160,359 full recomputations; no observed failures. |
| [Continuous weighted-fairness screen](continuous-weighted-pilot/README.md) | One resource; four event streams and eight independent algorithm phases per stream; continuous competitor left unrounded | Integer DPDRF 88.05% versus continuous method 50.19% utilization; 52.75 versus 304.50 full updates per 100-time-unit trajectory; similar repeated mean CPU cost per event. |
| [Incremental-DRF service pilot](incremental-drf-pilot/README.md) | Four matched 100-unit traces; no incumbent preemption in DRF | DPDRF utilization 85.92% / 79.31% versus 99.50% / 98.37%; higher minimum and lower-tail service under DPDRF; 658 completed DRF users depart unserved. |
| [Extended-PDRF pilot, historical nearest arrivals](incremental-drf-pilot/extended-results/README.md) | Ordinary DPDRF, unreserved extension, 7.5% reserve, and incremental DRF | Unreserved extension has 8,151 full recomputations and is dropped as a candidate. Reserved extension improves utilization; nearest arrivals are later superseded. |
| [Cutoff-arrival reserve search](incremental-drf-pilot/reserve-search-results/README.md) | Ordinary control and 5%, 7.5%, 10% reserves on the same four traces | 5% attains 92.99% / 85.13% utilization at 2.65 times control CPU; no unique optimal reserve established. |
| [Reserve tradeoff regressions](incremental-drf-pilot/reserve-refinement-results/README.md) | Six reserve levels on the same four traces; ordinary DPDRF control | Reserve choice depends on use case; plots separate post-full/rolling utilization, controller CPU, task starts, and task stops. Further reserve runs paused. |

The one-resource continuous competitor is a separate historical screen and is not combined with the two-resource DRF comparison. Earlier unreserved extension and nearest-rounded arrival variants are not current candidates. Large event counts from a single long trajectory are not independent workload replication. Static task-count agreement with DRF is not unused-capacity measurement.

## Validation and reproduction

Individual reports link code, summaries, figures, exact workload settings, and raw-data hashes. Large raw outputs are stored in verified ZIP parts; use the shared assembler with the desired results directory:

    python experiments/incremental-drf-pilot/assemble_raw.py --results experiments/incremental-drf-pilot/timing-nonreset-results

Extract the verified archive before raw-data postprocessing. The non-resetting timing runner reuses the saved traces/calibrations from the baseline and scaled timing directories. Retain the sibling directory layout. Source commands document reproduction, not permission to launch another workload run.

Focused checks and saved-data postprocessing are distinct from workload experiments. The finite-state equation checks concern the analytical core; the timing validator checks fixed-pool oracles, arrivals/departures during computation, occupancy, service integrals and non-resetting behavior:

    python analysis/validate_departure_equations.py
    python experiments/incremental-drf-pilot/validate_timed.py

Python 3.12.14 was used in the recorded runs; plotting dependencies are in [requirements-plots.txt](../requirements-plots.txt). Use fresh output directories rather than overwrite a numerical checkpoint. Historical wall-clock execution caps are not reproducible simulated horizons; consult each report's stopping rule.
