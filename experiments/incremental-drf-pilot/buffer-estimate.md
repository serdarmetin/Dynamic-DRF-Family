# Empirical reserve estimation from existing traces

25 November 2026. **Historical estimate from plain-policy traces**, not a current reserve-selection instruction. The [reserve regressions](reserve-refinement-results/README.md) record the later trade-off study; the [model](../../DPDRF-model.md) gives current settings. This estimate used saved data only.

## Quantity estimated

For each resource r and a window starting at s, define X_r(t) as cumulative resources required by newcomer allocations minus resources released by departures since s. The observed buffer requirement is B_r(s,Delta) = max(0, max over s <= t < s+Delta of X_r(t)). Resource quantities below are divided by total capacity R_r. Both resources must fit simultaneously.

We reconstruct demand-vector membership from the saved events. For buffered arrivals the allocated resource increment is recorded directly. At an arrival-triggered recomputation, the original retained-h integer proposal is included as requested capacity, even though it was not admitted unchanged. Its task count is calculated algebraically from the retained target; no allocation policy is executed. All 142 triggering arrival/departure requests in this dataset had positive proposals when applicable. No zero-allocation arrival trigger was found.

Departure decrements use the saved pre-recomputation utilisation where applicable. Full redistribution changes are excluded from the arrival/departure flow series. Consequently, fixed windows spanning a reset combine observed flows under the original sequence of retained targets; they are descriptive workload estimates under that policy, not a hypothetical execution without recomputation.

## Data and validation

The same four 100-unit trajectories contain 160,359 events, 142 completed recomputation intervals and four right-censored terminal intervals. Mean session duration is one time unit, arrival rate is 200 per unit, and initial population is 200. These time units have not been calibrated to real seconds.

Every pre-reset interval flow is reconciled against recorded utilisation, including the unserved terminal arrival request. Exact rational demand totals recover the retained target at saved distribution snapshots. No terminal arrival proposal rounds to zero in these traces.

## Why not estimate a reserve only from the old intervals?

The old intervals end when the original buffer/trigger says to recompute. Their lengths and peaks are selected by the existing policy. Their duration-weighted mean peak requirements are 11.32% and 12.60%, with weighted population standard deviations 3.59 and 5.46 percentage points. These describe the original intervals; treating them as independent unconstrained future fluctuations would be circular.

Instead, also examine nonoverlapping fixed-duration windows anchored at time zero in each run. Within each chosen horizon all windows have equal duration, so equal window weight is also time weight. The table uses per-resource empirical 97.5th percentiles and checks joint coverage on the paired observed peaks. At least 95% in-sample joint coverage follows from these marginal quantiles; no Gaussian assumption is needed.

| Window / mean session duration | Expected arrivals | Mean peak, resources 1 / 2 | Population SD, resources 1 / 2 | Reserve at marginal 97.5th percentiles, resources 1 / 2 | Observed joint coverage |
| --- | ---: | --- | --- | --- | ---: |
| 0.05 | 10 | 1.45% / 1.36% | 1.29 / 1.22 pp | 4.58% / 4.35% | 96.01% |
| 0.10 | 20 | 2.12% / 2.00% | 1.83 / 1.72 pp | 6.71% / 6.28% | 95.95% |
| 0.25 | 50 | 3.50% / 3.28% | 2.84 / 2.61 pp | 10.37% / 9.36% | 95.88% |
| 0.50 | 100 | 4.90% / 4.63% | 3.85 / 3.53 pp | 14.59% / 12.55% | 96.00% |
| 1.00 | 200 | 6.73% / 6.38% | 4.96 / 4.45 pp | 17.93% / 16.22% | 96.50% |

## Provisional operating points

A simple reserve of 7.5% of each total resource is a reasonable candidate if the desired absorption horizon is 0.1 mean session durations. It covers 98.25% of recorded paired peaks in the 4,000 fixed windows of that length. Mean plus two SD gives 5.78% / 5.44%, but covers only 92.63% jointly: the distribution of positive maxima is skewed, and a normal-coverage interpretation would be incorrect.

For a smaller-reserve alternative, 5% of each resource covers 97.79% of 0.05-duration windows, but only 89.10% of 0.1-duration windows. Conversely, 7.5% covers only 86.31% of 0.25-duration windows. There is no horizon-independent optimum.

These are absorption-horizon targets, not instructions to recompute periodically and not estimated mean times between threshold crossings. The simulation horizon/window length is a choice for describing fluctuations; selecting it requires an operational latency or recomputation-cost objective.

## Policy interpretation and limitations

- A reserve is a minimum amount retained, not a promise that total unused capacity equals that amount. Demand-mix slack and indivisibility may leave more. Limiting extended-PDRF extras cannot create a reserve larger than the residual already left by base PDRF; any such case needs an explicit fallback rule if a hard minimum reserve is required.
- This audit can inform a reservation rule for the extension. It does not predict that a 7.5% reserve will produce 92.5% utilisation, since both resources, demand mix, and one-pass extension constraints matter.
- A new allocation policy changes newcomer task counts and resources later released by departures. Actual recomputation frequency, coverage and service under extended PDRF require a separately authorized experiment.
- Fixed windows crossing resets are flagged by count in the machine-readable results (142 of 4,000 at horizon 0.1). Reset-dependent recorded allocations make the estimates conditional on the old policy.
- Four workload trajectories supply descriptive estimates, not independent 4,000-replicate trials or out-of-sample statistical guarantees. No normal confidence interval or universal optimality claim is made.

Reproduce the postprocessing with `python experiments/incremental-drf-pilot/estimate_buffer.py`. Detailed interval and fixed-window summaries are in `results/buffer_estimate.json` and `results/buffer_interval_requirements.json`.
