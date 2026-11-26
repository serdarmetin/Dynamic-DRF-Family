# Sweep batch 01: demand spread and capacity

27 November 2026. First numerical sweep batch under the consolidated three-policy frame. This is an initial resolution pass, not the final replication/long-horizon study.

## Design

Reference demand spread parameters 0.05, 0.15 and 0.25; capacity multipliers 1×, 2× and 4× (initial k = 1.5, 3 and 6); two independent replicate blocks. Each replicate regenerates its 200-user initial demand pool and newcomer demands. Capacities are recalibrated by bisection for each pool and then fixed during the trajectory. Reference generation center 0.5 and integer grid 10,000 are unchanged. Report actual dominant-share CV in calibration_comparison.csv: the generator parameter is not the post-calibration dominant-share standard deviation.

Poisson arrivals remain 200/unit and exponential mean residence remains one unit. All policies share each demand/session trace. Capacity conditions reuse the same trace; spread conditions use paired random seeds and the same temporal shocks. There are two independent replicate blocks, not 18 independent replicates. Each case has a 10-unit horizon, zero-computation controls, a one-second mapping, and a one-minute mapping. The mappings scale both interarrivals and residence; changing population load independently is reserved for later batches.

The three policies and finite-time event semantics are unchanged from the timing pilots. DPDRF uses the one-pass cutoff extension with nominal 7.5% reserve and a 10% departure trigger. Base PDRF is never reduced to impose a hard residual fraction. DRF has no reserve; the resetting comparator releases all incumbent allocations on a trigger, while the non-resetting comparator never resets after initialization. Task execution changes remain instantaneous and are counted separately. Costs are recalibrated for each workload/capacity using the shared Python kernels.

## Mean utilization

At 4× capacity and one-second sessions, DPDRF improves mean utilization over resetting DRF by 3.14–16.71 percentage points across the spread/resource cells. Each of those resource cells favors DPDRF in both replicates. At the one-minute mapping, resetting DRF has higher mean utilization in 18 of 18 resource cells. Non-resetting DRF retains high utilization across the batch. Demand spread shifts the observed crossover; two replicates are insufficient for an exact boundary.

Each table entry pools equal 10-unit horizons from two replicates. Values are resource 1 / resource 2 percentages. Per-replicate minima, maxima and sample standard deviations are in comparison.csv; two replicates do not support a precise confidence interval or a universal crossover estimate.

| Spread | Capacity | Timescale | DPDRF | Resetting DRF | Non-resetting DRF |
|---|---|---|---:|---:|---:|
| 0.05 | 1× | 1 s | 88.36% / 90.62% | 92.37% / 94.84% | 99.68% / 99.69% |
| 0.05 | 1× | 60 s | 88.36% / 90.62% | 95.92% / 98.54% | 99.67% / 99.67% |
| 0.05 | 2× | 1 s | 88.28% / 89.70% | 89.13% / 90.86% | 99.42% / 99.39% |
| 0.05 | 2× | 60 s | 88.36% / 89.76% | 95.62% / 97.48% | 99.39% / 99.28% |
| 0.05 | 4× | 1 s | 87.16% / 88.61% | 84.01% / 85.47% | 99.16% / 98.89% |
| 0.05 | 4× | 60 s | 87.50% / 88.94% | 95.25% / 96.89% | 99.14% / 98.95% |
| 0.15 | 1× | 1 s | 85.12% / 90.12% | 88.33% / 93.03% | 98.64% / 99.74% |
| 0.15 | 1× | 60 s | 85.12% / 90.12% | 93.22% / 98.13% | 98.74% / 99.75% |
| 0.15 | 2× | 1 s | 85.70% / 90.44% | 83.94% / 88.57% | 97.77% / 99.55% |
| 0.15 | 2× | 60 s | 85.69% / 90.43% | 92.95% / 98.03% | 97.81% / 99.55% |
| 0.15 | 4× | 1 s | 86.48% / 91.12% | 77.59% / 81.89% | 96.83% / 99.17% |
| 0.15 | 4× | 60 s | 86.48% / 91.13% | 92.60% / 97.73% | 96.92% / 99.19% |
| 0.25 | 1× | 1 s | 87.84% / 88.06% | 87.18% / 87.31% | 98.74% / 99.05% |
| 0.25 | 1× | 60 s | 87.68% / 87.88% | 95.67% / 95.95% | 98.76% / 99.02% |
| 0.25 | 2× | 1 s | 88.40% / 88.55% | 80.82% / 80.83% | 97.47% / 98.58% |
| 0.25 | 2× | 60 s | 88.41% / 88.56% | 95.50% / 95.72% | 97.59% / 98.60% |
| 0.25 | 4× | 1 s | 89.16% / 89.28% | 72.66% / 72.56% | 96.68% / 98.20% |
| 0.25 | 4× | 60 s | 89.03% / 89.14% | 95.04% / 95.13% | 96.75% / 98.24% |

![Utilization differences by spread, capacity, and timescale](utilization_regions.png)

Positive cells favor DPDRF over the specified resetting DRF adaptation. These are averages over two replicate blocks. paired_effects.csv reports within-replicate differences, their ranges, and how many replicates favor DPDRF; it does not treat the paired capacity/spread cells as independent replicates. Zero-cost controls are retained in comparison.csv so allocation differences are distinguishable from the net effect of scheduling time. The figures do not establish a universal threshold, and the non-resetting comparator remains a separate control against attributing release/refill costs to iterative allocation inherently.

![Modeled controller work](controller_regions.png)

## Service, response and variation

comparison.csv records equally weighted completed-user accumulated-service minima, lower percentiles, median and p90, with session-average dominant-share measures kept separate. Waiting is measured in absolute physical seconds among served completed users, including zero waits; p95/p99 and unserved departures are separate. Initial users are identified and incomplete users remain in raw records. Pooled service distributions combine completed users; uncertainty summaries are computed at the independent replicate level. The file also records actual rolling residuals, duration-matched post-full residual references, and counts of full allocations leaving less than 7.5% on any resource. Those references exclude startup before the first completed fill and are not counterfactual allocations.

Per-case summary files additionally record completed allocation-interval duration and utilization variation, attempt rates, successful-recomputation start/stop counts, and terminal utilization. In this finite-time model those intervals run between full allocation completions; they are not silently identified with the analytical model’s intervals ending at recomputation attempts. Startup and unfinished final intervals contribute to total utilization but are excluded from completed-interval means. Non-resetting DRF has no subsequent full-recomputation intervals, so those summaries are absent rather than invented.

## Response-time cohorts

Startup and newcomer response are reported separately, without discarding either cohort. In this short horizon about a tenth of completed users belong to the simultaneous initial pool. Their first-service delays include initialization, so all-user tail statistics need not describe ordinary arrival admission. The table counts settings (of nine spread/capacity cells) where DPDRF has a lower statistic; it is descriptive, not nine independent trials. Unserved users remain separate counts, not assigned an artificial finite first-service wait.

| Cohort | Timescale | Statistic | Lower than resetting DRF | Lower than non-resetting DRF |
|---|---|---|---:|---:|
| All completed served users | 1 s | mean | 9/9 | 9/9 |
| All completed served users | 1 s | p95 | 0/9 | 9/9 |
| All completed served users | 1 s | p99 | 9/9 | 9/9 |
| Newcomers only | 1 s | mean | 9/9 | 9/9 |
| Newcomers only | 1 s | p95 | 9/9 | 9/9 |
| Newcomers only | 1 s | p99 | 9/9 | 9/9 |
| All completed served users | 60 s | mean | 9/9 | 9/9 |
| All completed served users | 60 s | p95 | 0/9 | 9/9 |
| All completed served users | 60 s | p99 | 0/9 | 9/9 |
| Newcomers only | 60 s | mean | 9/9 | 9/9 |
| Newcomers only | 60 s | p95 | 9/9 | 9/9 |
| Newcomers only | 60 s | p99 | 9/9 | 9/9 |

Thus response-time claims must name the cohort and statistic. Mean response and newcomer admission tails can improve even when the all-user p95 is worse because of startup. No universal one-full-calculation worst-case bound is inferred from these observations.

## Validation and retained data

36 independent zero-time oracle checks passed: plain existing cutoff DPDRF and original incremental DRF were compared in allocations, occupancy and integrated utilization for every case. Integer feasibility, terminal occupancy reconstruction and per-user service-integral identities passed. No service-guarantee failure occurred in this batch; all operating lifetimes are censored at the prescribed horizon. The runner stops on a failure rather than silently aggregate unequal observation windows. The focused timing validator also passes.

Only simulator overhead was optimized: identical interpolated operation costs are memoized by population and operation type. This does not change calibrated kernels or event semantics. Completed case outputs are checkpointed before the next case begins. Historical pilots are untouched.

Each case directory holds the exact workload/capacities, calibration, detailed summary and oracle validation. Workload directories hold initial integer demands, capacity-ratio calibration and traces. Compressed raw user records, full-allocation records and shared traces are stored in verified raw_outputs.zip parts. summary.json is a compact index and aggregate; detailed per-case summaries retain the original trial metrics. The postprocessor does not execute allocation policies.

Run the shared archive assembler with --results pointing here before extracting raw_outputs.zip. The batch runner and postprocessor are run_sweep_batch.py and analyse_sweep_batch.py in the parent directory. Reproduction requires a fresh output directory and recalibrates costs; recorded timed trajectories are specified by their saved calibration. Exact zero-cost controls are deterministic.

This batch resolves demand-spread/capacity interaction at one arrival/departure population regime and two physical time mappings. More independent repetitions, longer horizons and targeted event-intensity/duration series remain before manuscript-level robustness claims. No new buffer optimization or hardware switching-cost model was introduced.
