# Matched comparison with fresh PDRF

[Experiment overview](../README.md) · [Model and research roadmap](../../DPDRF-model.md)

This first matched baseline experiment holds the existing synthetic workload fixed. It compares current DPDRF, the earlier arrival-only policy, and fresh PDRF at every event. Plain PDRF is used throughout, with no heuristic extension or anticipatory trigger.

## Protocol

| Parameter | Setting |
|---|---|
| Resources | 2 |
| Initial declared demands | Same 200 users as the static calibration |
| Initial capacity multiplier | k = 1.999 |
| Capacity ratio | Calibrated by the existing bisection; fixed throughout each run |
| Initial dominant-share coefficient of variation | 0.328424 |
| Arrivals | Poisson rate 200 |
| Sessions | Independent exponential, rate 1 per user; mean duration 1 |
| Trajectories | 4 independent event streams, run IDs 0–3 |
| Horizon | 100 mean-session time units per trajectory |
| Seeds | Arrival 20261123 + 4 run; demands +1; durations +2 |
| Departure trigger | More than 10% relative decrease on both referenced resources; skip an empty system |

These are four temporal replications of one demand-generation law, initial demand set, capacity setting, and spread regime. They do not establish generality across demand sets or spreads. Each allocated task is assumed to consume its declared Leontief demand vector continuously.

All policies receive exactly the same events within a trajectory. Session durations are independent of allocations. The exogenous event generator uses the earlier pilots' random streams; all four arrival-only trajectories reproduce their previously saved results, and current DPDRF run 0 reproduces its saved first-100-time-unit comparison exactly.

Fresh PDRF recomputes after every arrival and after every departure leaving a nonempty system. Full calculations retain unrounded k until the final user-task floor. All policies call the same unchanged exact Fraction allocation kernel. An empty system has nothing to allocate and is skipped. Initialization is excluded from subsequent full-attempt and operation counts.

Each policy is observed until its own first service-guarantee failure or the horizon. Common-horizon results stop at the earliest policy failure or the horizon. Events at that stopping time are included in attempt/operation counts for each policy; utilization integrates the preceding allocation up to the stopping time. No failures occurred here, so own and common horizons coincide at 100 in every run.

## Pooled matched results

There are **160,359 events: 80,171 arrivals and 80,188 departures**, across 400 observed time units per policy.

| Measurement | Arrival-only | DPDRF, 10% departure trigger | Fresh PDRF |
|---|---:|---:|---:|
| Resource 1 time-weighted utilization | 75.76% | **85.92%** | 85.70% |
| Resource 2 time-weighted utilization | 69.90% | **79.31%** | 79.20% |
| Full recomputations | 4 | **142** | 160,359 |
| Arrival-triggered recomputations | 4 | 70 | 80,171 |
| Departure-triggered recomputations | 0 | 72 | 80,188 |
| Full recomputations per time unit | 0.010 | 0.355 | 400.898 |
| Events per full recomputation | 40,089.75 | **1,129.29** | 1 |
| Arrivals served without recomputation | 80,167 | 80,101 | 0 |
| Task starts at full recomputations | 9 | 7,828 | 647,143 |
| Task stops at full recomputations | 519 | 8,578 | 342,383 |
| Total task operations at full recomputations | 528 | **16,406** | 989,526 |
| Mean operations per successful recomputation | 132.00 | 115.54 | 6.17 |
| Incumbent task changes at full recomputations | 519 | **16,155** | 684,309 |
| All task starts/stops after initialization | 540,732 | **628,842** | 1,294,538 |
| Observed service-guarantee failures | 0 | 0 | 0 |

Relative to fresh PDRF, current DPDRF uses **99.911% fewer full recomputations**, **98.342% fewer recomputation-associated task operations**, and **97.639% fewer incumbent task changes**. Including ordinary newcomer starts and departure stops, total task operations decrease by **51.423%**. The all-operation comparison avoids attributing a saving merely to moving newcomer starts outside full recomputations. Counts represent task starts/stops, not measured execution or context-switch time.

The very low recomputation count of the arrival-only policy comes with lower utilization. The departure trigger restores utilization in this setting while retaining most of the reduction in full allocations.

## Paired utilization variation

The following differences are **DPDRF minus fresh PDRF**, in percentage points, over each identical time horizon.

| Run | DPDRF full recomputations | Fresh full recomputations | Resource 1 difference | Resource 2 difference |
|---|---:|---:|---:|---:|
| 0 | 31 | 40,537 | +0.584 | +0.451 |
| 1 | 30 | 40,265 | −0.552 | −0.685 |
| 2 | 49 | 39,704 | +0.606 | +0.469 |
| 3 | 32 | 39,853 | +0.244 | +0.228 |
| Mean | 35.5 | 40,089.75 | **+0.221** | **+0.116** |
| Sample SD of paired difference | — | — | 0.541 | 0.545 |

These small differences change sign between trajectories. The result is similar observed utilization, not established utilization superiority or a formal equivalence result. Fresh PDRF is a rounded fair allocation, not a maximum-occupancy optimizer. Retaining a target subject to integer feasibility can occasionally allocate more than recomputing a new continuous target and flooring it, so a small utilization advantage is not contradictory.

![Matched post-event utilization](results/utilization_events.png)

The graph shows individual post-event values over the first 5,000 arrivals and departures of run 0. Its horizontal axis is event index, with no time-window averaging. The pooled results above integrate utilization in simulated time, rather than averaging these plotted event samples.

## Allocation intervals and censoring

| Completed-interval statistic | Arrival-only | Current DPDRF | Fresh PDRF |
|---|---:|---:|---:|
| Completed intervals | 4 | 142 | 160,359 |
| Mean duration | 6.581 | 2.733 | 0.002494 |
| Duration population SD | 2.824 | 3.800 | 0.002500 |
| Mean resource 1 interval utilization | 86.95% | 86.82% | 85.67% |
| Resource 1 interval utilization population SD | 1.33 pp | 4.76 pp | 1.44 pp |
| Mean resource 2 interval utilization | 81.60% | 80.06% | 79.14% |
| Resource 2 interval utilization population SD | 0.81 pp | 6.09 pp | 4.85 pp |

There are four unfinished final intervals and four censored lifetimes per policy. The completed-only statistics do not estimate full expected interval duration or mean lifetime. For example, current DPDRF's total time divided by attempts is 400/142 = 2.817, distinct from its completed-only mean of 2.733. Time-weighted utilization includes all observed time, including unfinished intervals. Per-run interval statistics and final ages are retained in the summary.

## Reference-implementation computation costs

| Process CPU time across four trajectories | Arrival-only | Current DPDRF | Fresh PDRF |
|---|---:|---:|---:|
| Full-allocation kernel calls | 0.0031 s | 0.0958 s | 115.0896 s |
| Policy event processing, including kernel | 0.3632 s | 0.4887 s | 127.2381 s |

These are single-execution measurements from the same Python exact-arithmetic kernel and process, not production scheduler benchmarks. Initialization, event generation, utilization integration, and CSV output are outside policy-event timing. Kernel time is contained in policy-event time and must not be added again. Event processing includes trigger/fit decisions, state changes, checks, and bookkeeping. Policy execution order rotates between events. Python 3.12.14 on Linux x86_64 was used. Simulated clocks do not include these costs, and no actual task execution is timed.

## Validation, files, and reproduction

`validate.py` checks final-task rounding, release-before-recomputation and survivor-only costs, empty-system handling, failure without applying the candidate, matching event counts, and agreement with both historical policies on an initial segment. The completed outputs were also checked against the four saved arrival-only trajectories and the saved current-DPDRF run-0 prefix. Interval durations and integrals reconcile with each full run, and the raw archive's CRC and SHA-256 checks pass.

- `run_matched.py`: shared event streams, all three policies, exact full allocations, costs, intervals, and aggregation.
- `results/runs.csv`: individual observed-horizon outcomes and seed triplets.
- `results/common_horizon_runs.csv`: matched-horizon outcomes; identical here because no policy failed.
- `results/summary.json`: configuration, source hashes, pooled results, per-run interval variation, trace hashes, and checksums.
- `results/paired_differences.json`: paired utilization differences, sample SD, and range.
- `results/raw_outputs.zip.part01` through `part08`: parts of the complete raw ZIP, retained to keep individual files manageable. `raw_archive_manifest.json` records ordered part and archive hashes.
- The reassembled `raw_outputs.zip` contains **every exogenous event and post-event policy utilization**, every full attempt, and every completed or censored allocation interval. No per-event subsampling is used.
- `plot_results.py`: graph reproduction; numerical core uses the standard library, plotting uses matplotlib.

From the repository root:

```sh
python experiments/matched-pdrf-pilot/validate.py
python experiments/matched-pdrf-pilot/assemble_raw.py
python experiments/matched-pdrf-pilot/plot_results.py
```

To rerun into a separate directory:

```sh
python experiments/matched-pdrf-pilot/run_matched.py --output /tmp/dpdrf-matched-rerun --runs 4 --horizon 100
python experiments/matched-pdrf-pilot/plot_results.py --results /tmp/dpdrf-matched-rerun
```

The rerun writes a complete ZIP directly. Numerical allocations, events, and integrals are reproducible; CPU measurements, wall time, ZIP container timestamps, and thus timing-bearing file checksums can vary. This pilot fixes one initial demand set and spread. Broader independent workload replication remains necessary before a general performance claim.
