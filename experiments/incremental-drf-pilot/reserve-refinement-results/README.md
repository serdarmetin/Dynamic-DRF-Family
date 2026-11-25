# Reserve tradeoff: regressions and deployment-dependent choice

25 November 2026. The authorized six-level reserve study is complete. **Present reserve as a parameter to choose according to the use case; no universal value is selected.** The previously suggested 4% is an illustrative compromise, not an agreed deployment default. Further buffer optimization is paused. **The user selected 7.5% reserve for all remaining experiments on 25 November 2026.** This fixes the experimental configuration while retaining use-case-dependent deployment choice. The immediate priority is identifying contexts where stronger lower-end service warrants the utilization and allocation-change tradeoffs.

## Fixed setting

Four previously used independent 100-time-unit traces, 200 initial users, Poisson arrival rate 200, exponential departure hazard 1, initial k = 1.999, unchanged two-resource demand law and exact capacities. The same 160,359 external events feed all seven policies. Six reserves: 2.5%, 4%, 5%, 6%, 7.5%, 10%; ordinary DPDRF is an execution control, not a zero-reserve extension. Newcomers are not restricted below the current maximum dominant share.

The algorithm retains base PDRF without flooring k first, one ascending base allocated-dominant-share extension pass, and the pre-extra share of the last successful extra-task recipient as the arrival cutoff. Base-zero/non-fitting arrivals trigger recomputation; a non-fitting extra alone keeps the feasible base allocation. Arrivals can consume the reserve. The 10% departure trigger is unchanged. Reserve restrictions apply to extension extras; base allocations are not reduced to enforce them.

All policies complete the common observation horizon and serve every observed user positively. Lifetimes remain censored. Only the 10% reserve has base-allocation reserve exceptions (two). Controller and binding delays remain instantaneous in simulated time. CPU measurements exclude external service observers and file output; policy measurement order rotates by event. No computational-speed advantage over incremental DRF is established.

## Utilization regression and dynamic decomposition

For each matched trace, fit a separate intercept and a common reserve slope. Utilization uses a linear response; each cost component below uses a log response. There are six reserve levels and four independent traces, not 24 independent workloads. The fits are descriptive within the tested 2.5%-10% range, rather than established functional laws or predictions for other demand/capacity regimes.

![Observed utilization and linear regressions](reserve_refinement.png)

The post-full reference is actual utilization immediately after each successful full distribution, weighted by the duration of its subsequent interval, including the final censored interval. Rolling utilization is duration-weighted over the same operating horizon. Their difference separates the retained allocation reference from net subsequent arrival/departure dynamics. It is not a count of gross buffer usage or a causal comparison under fixed intervals.

Each paired entry is resource 1 / resource 2. Utilization entries are percentages; changes are percentage points.

| Reserve | Post-full reference | Rolling utilization | Net dynamic change |
|---|---:|---:|---:|
| 2.5% | 97.35 / 87.63 | 94.49 / 86.46 | -2.86 / -1.17 |
| 4% | 95.84 / 85.90 | 93.45 / 85.51 | -2.39 / -0.40 |
| 5% | 94.84 / 85.21 | 92.99 / 85.13 | -1.84 / -0.08 |
| 6% | 93.92 / 84.43 | 92.56 / 84.75 | -1.37 / +0.32 |
| 7.5% | 92.35 / 82.73 | 91.48 / 83.76 | -0.88 / +1.03 |
| 10% | 89.92 / 81.36 | 90.61 / 83.12 | +0.69 / +1.75 |

Smaller reserves allow higher immediate allocation but show larger net losses on resource 1 before the next distribution. The 10% configuration has positive net change on both resources. Negative net change does not mean the buffer is unused; arrivals and departures can both be substantial while net usage falls. Resource-mix slack makes realized residuals differ from configured reserves.

## Computation and allocation changes

![Observed cost components and log-linear regressions](reserve_cost_components.png)

The panels and table deliberately keep controller CPU, task starts, and task stops separate. CPU/process overhead and memory/runtime operations have different bottlenecks and scaling, and cannot be added without a deployment-specific conversion. The coefficient for starting a task may also differ from stopping one and may depend on its memory footprint, lost progress, runtime, and hardware.

CPU and counts are totals over all four traces. Incumbent starts/stops exclude initialization, fitting newcomers, and external departures; they count task-unit changes during full redistributions.

| Reserve | Full recomputations | Controller CPU seconds | Incumbent starts | Incumbent stops |
|---|---:|---:|---:|---:|
| 2.5% | 1,501 | 2.820 | 15,100 | 33,516 |
| 4% | 929 | 1.930 | 12,379 | 29,868 |
| 5% | 785 | 1.726 | 10,940 | 29,805 |
| 6% | 646 | 1.490 | 9,140 | 28,445 |
| 7.5% | 470 | 1.227 | 6,903 | 24,887 |
| 10% | 384 | 1.126 | 6,100 | 25,291 |

Use the measured cost vector C(b) = (T_CPU(b), N_start(b), N_stop(b)), alongside utilization, rather than asserting that one cost dominates another. A use case may introduce coefficients to express components in a common unit (for example monetary cost); only then is a weighted sum interpretable. Process CPU time must not be silently added to wall-clock switching latency. Per-task costs can be replaced by heterogeneous costs when a concrete workload is selected. Contention and overlap may require a richer implementation model.

## Regression summary

Slopes use reserve in percentage points (for example 4% to 5% is +1). Relative cost changes refer to the fitted log response. R-squared removes trace-specific intercepts and is calculated in the response space used for fitting. CPU is a single execution per workload, not a replicated production benchmark.

| Response | Change per +1 reserve point | Within-trace R-squared |
|---|---:|---:|
| Resource 1 rolling utilization (%) | -0.52 pp | 0.965 |
| Resource 2 rolling utilization (%) | -0.45 pp | 0.953 |
| Full recomputations | -16.42 % relative | 0.936 |
| Controller CPU seconds | -11.28 % relative | 0.883 |
| Incumbent task starts | -12.04 % relative | 0.927 |
| Incumbent task stops | -3.85 % relative | 0.706 |

## Validation and retained evidence

The independent Fraction reference passes 10,500 transitions, including 126 exact cutoff ties, 183 infeasible extras with fitting base service, and 187 arrivals without a cutoff. All four trace hashes and plain-DPDRF results match the historical control. Twelve repeated 5%/7.5%/10% trajectories reproduce utilization and discrete counters; CPU is measured again. Observation windows match for 80,971 users across seven policies. Fifty-six independent resource-integral checks reconstruct utilization from task-service integrals.

`summary.json` contains original per-run/pooled measurements; `validation.json` contains the checks. `tradeoff.csv` adds the dynamic decomposition; `decision.json` records the deployment-dependent interpretation and regression coefficients. The postprocessing script verifies its regression slope against an explicit trace-intercept least-squares design. No new workload was generated to create the plots or decomposition.

Raw users, events, and full-allocation logs are retained in verified split ZIP archives. Follow [assembly instructions](../README.md#raw-archives), substituting `reserve-refinement-results`. Postprocessing does not rewrite raw archives. Reproduction commands:

```bash
# Starting another workload simulation requires user confirmation.
python experiments/incremental-drf-pilot/run_reserve_search.py --output /tmp/dpdrf-reserve-rerun --reserves 0.025 0.04 0.05 0.06 0.075 0.10
# Existing-data checks and plots:
python experiments/incremental-drf-pilot/validate_reserve_refinement.py
python experiments/incremental-drf-pilot/analyse_reserve_refinement.py
```

Analysis and validation read the retained `reserve-refinement-results` directory. Core scripts use the standard library; plotting uses NumPy and Matplotlib. The recorded workload run, including final CSV writing, took approximately 46 seconds. The next stage is use-case selection, rather than continued reserve optimization.
