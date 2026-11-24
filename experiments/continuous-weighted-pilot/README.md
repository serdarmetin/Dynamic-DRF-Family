# One-resource comparison with continuous weighted fairness

[Experiment overview](../README.md) · [Model and research roadmap](../../DPDRF-model.md)

This is a screening comparison against **Algorithm A, Section 4 of Dynamic Weighted Fairness with Minimal Disruptions**, by Sungjin Im, Benjamin Moseley, Kamesh Munagala, and Kirk Pruhs [1]. We retain its continuous allocations. We do not floor them, impose a one-task minimum, add a utilization trigger, or develop a new multi-resource version.

## Published procedure and common setting

The algorithm assigns a newcomer half its current weighted fair share. It resets all allocations to half their current fair shares when total active weight crosses a randomly shifted power-of-two threshold. Between resets, incumbent allocations persist. Its arrival–departure theorem concerns a single divisible resource; the paper's DRF extension concerns arrivals only. This experiment therefore uses one resource for both methods.

All user weights are one. With n active users and capacity R, a newcomer's continuous allocation is R/(2n). Draw theta uniformly from [1/2,1) once per execution and use thresholds theta times integer powers of two. The current threshold interval is half-open: lower <= n < upper. Equality has probability zero in the ideal continuous randomization. Empty systems release all capacity and restart with the same theta at the next arrival. This procedure introduces no admission queue.

Equal resource entitlements are the unweighted one-resource DRF reference. User demand sizes affect DPDRF's integer task counts and the continuous allocation's equivalent fractional task rate, rather than becoming priority weights.

## Inputs, initialization, and replication

| Parameter | Setting |
|---|---|
| Resources | 1, shared capacity for both methods |
| Initial users | 200 |
| Scalar per-task demands | Maximum component of each original reference demand pair |
| New demands | Same projection of each original arriving demand pair |
| Initial demand mean / population SD / CV | 5,086.19 / 1,633.39 / 0.321143 |
| Largest initial per-task demand | 9,507 |
| Capacity | R = 1.999 × 200 × 9,507 = 3,800,898.6 |
| Initial DPDRF multiplier | k = 1.999 |
| Arrivals / sessions | Poisson rate 200; independent exponential durations of mean 1 |
| Exogenous trajectories | The same four seeded event streams as the matched PDRF pilot |
| Horizon | 100 mean-session time units per trajectory |
| Algorithm randomization | Eight independent theta draws per trajectory; seeds in phases.csv |
| CPU timing repetitions | Three repeats of the same inputs and phases; not extra workload samples |

Taking the maximum preserves the previously sampled positive reference dominant demand. There is no two-resource capacity calibration in this one-resource experiment: the subcycle total is n times the largest active per-task demand, making the capacity formula above exact.

DPDRF initializes with its usual full allocation on the 200 initial users. Algorithm A initializes by admitting those users sequentially at time zero according to its own rule. No artificial all-user reset is added at user 200. Initialization costs are kept separate. Initial utilization is 86.22% for DPDRF and ranges from 50.00% to 82.58% across the continuous executions.

DPDRF retains integer tasks, final-count rounding, the arrival insufficiency trigger, and the 10% departure trigger. The single-resource full target is R/n, the full multiplier is R/(n max d), and user i receives floor(R/(n d_i)). A failed k < 1 calculation is not applied. Integer feasibility comparisons use floor(R), exactly equivalent to comparisons against R because allocated quantities are integers.

Four demand/event realizations are used, with eight randomized continuous executions on each. Thus there are four DPDRF executions and 32 continuous executions, **not 32 independent demand/event realizations**. Aggregates normalize by each method's observed time or events. Session times are independent of allocated rates, as assumed in both models.

## Results over matched horizons

Each exogenous trajectory contains about 40,000 arrivals/departures; together they contain **160,359 events**. No DPDRF failure occurred, so every common horizon is 100. The continuous method has no integer-task service-failure condition; it remains continuous throughout.

| Measurement | Integer DPDRF | Published continuous method |
|---|---:|---:|
| Duration-weighted utilization | **88.05%** | **50.19%** |
| Utilization range across executions | 87.67–88.55% | 49.38–50.94% |
| Mean full updates per 100-time-unit trajectory | **52.75** | 304.50 |
| Full updates per time unit | 0.5275 | 3.0450 |
| Full updates per 1,000 events | **1.316** | 7.595 |
| Mean incumbent allocation changes per trajectory | **5,217** | 60,720.53 |
| Incumbent allocation changes per event | **0.130** | 1.515 |
| Intentional admission queue | None | None |

Within this setting DPDRF uses approximately **5.77 times fewer full updates** and **11.64 times fewer incumbent allocation changes**, while allocating 37.87 percentage points more of the resource on average. These are finite-horizon results.

For each event stream, averaging over its eight continuous threshold choices gives:

| Run | DPDRF utilization | Continuous mean utilization | DPDRF full updates | Continuous mean full updates |
|---|---:|---:|---:|---:|
| 0 | 87.74% | 50.31% | 55 | 399.5 |
| 1 | 88.25% | 50.11% | 47 | 294.5 |
| 2 | 88.55% | 50.17% | 59 | 163.0 |
| 3 | 87.67% | 50.16% | 50 | 361.0 |

Continuous reset counts range from 0 to 1,068 across individual executions. Random threshold placement strongly affects update frequency; one selected theta would give an unreliable impression. The range and phase seeds are retained rather than selecting a favorable realization.

![Matched individual-event utilization](results/utilization_events.png)

The horizontal axis counts arrivals and departures. The continuous curve averages algorithm phases **at the same event**; the shaded region is their range, not a confidence interval or time-window average. The numerical table integrates utilization by simulated time. The first 5,000 event rows retain every phase's value separately for graph reproduction.

The initialization difference does not explain the utilization gap: over the common window [5,100], after five mean session durations, utilization is **88.08% for DPDRF and 50.05% for the continuous method**.

## Computation costs

| CPU processing measure, microseconds | DPDRF | Continuous method |
|---|---:|---:|
| Mean cost per event: median of three timing repetitions | **0.744** | **0.753** |
| Range of repeated mean event costs | 0.712–0.779 | 0.730–0.770 |
| Mean cost of an ordinary event: median across repeats | 0.661 | 0.609 |
| Mean cost of an event causing a full update: median across repeats | 64.06 | 19.64 |

Average measured CPU costs are similar; the overlapping timing ranges do not establish a speed advantage. A DPDRF full update costs more individually in these implementations, but it is invoked less often. All events are processed and included in the overall event-cost denominator, including those without resets.

Process CPU timing excludes event generation, time integration, periodic diagnostic scans, output, and initialization. Both procedures use explicit per-user allocations; their execution order rotates. DPDRF uses exact integer counts and rational targets, while the competitor uses unrounded floating-point continuous resource quantities. An independent rational oracle verifies the latter's decisions and allocations. The measurements are Python implementation costs, not claims of optimal computational complexity or hardware scheduling latency. Lazy state representations or lower-level implementations could change timings without removing the allocation changes required by a reset.

Neither algorithm intentionally queues requests. The experiment has no model of controller backlog or measured real-time task execution; simulated event time excludes processing cost. The table does not assert that every event completes within these mean CPU times under every physical arrival rate.

## Service and validation

Newcomers are not restricted by the largest existing demand. Across the four trajectories, **61 arrivals exceed the initial pivot demand and 412 exceed the active-set pivot immediately before arrival**. They remain in the experiment; no arrivals were filtered out. All DPDRF users receive positive integer task counts before stopping. The continuous method deliberately retains allocations corresponding to less than one task; the smallest audited value is approximately 0.808 tasks.

`validate.py` compares a separately written exact-rational threshold oracle with the continuous implementation, including boundary crossings, empty/restart behavior, feasibility, and the quarter-of-current-equal-share lower bound. It independently reconstructs the one-resource PDRF subcycle formula and checks rounding, positive service, survivor changes, and failure without applying a candidate. Periodic audits during the experiment verify feasibility and policy invariants outside CPU timing. All three timing repetitions reproduce the same non-timing run outcomes and raw numerical CSV hashes exactly.

Incumbent changes count **users whose allocations change**, excluding the newcomer and the departed user. This is a comparable disruption measure. We do not equate continuous rate changes to integer task starts/stops or claim to measure physical task interruptions. Completed interval duration/utilization statistics and unfinished final ages are recorded per execution; lifetime and final intervals remain censored.

The result supports leaving discrete adaptation aside at this screening stage. It does not establish dominance over all weighted instances, over the paper's arrival-only DRF algorithms, or over an unimplemented multi-resource arrival–departure extension.

## Files and reproduction

- `run_comparison.py`: exact one-resource DPDRF and faithful equal-weight continuous Algorithm A.
- `benchmark.py`: three CPU timing repetitions and exact numerical-agreement checks.
- `validate.py`: independent oracle and focused arithmetic/operational checks.
- `plot_results.py`: individual-event plot.
- `results/initial_demands.csv`: original pairs and scalar projection.
- `results/runs.csv` and `common_horizon_runs.csv`: every policy/phase outcome; common and own horizons coincide here.
- `results/phases.csv`: all randomization seeds, theta values, initial bands, and initial utilization.
- `results/summary.json`: parameters, source hashes, aggregates, per-execution cost/interval statistics, and output hashes.
- `results/timing_repetitions.csv` and `timing_summary.json`: measured costs and repetition ranges, without treating repeats as workload replications.
- `results/validation.json`: late-window comparison and newcomer pivot exceedances.
- `results/raw_outputs.zip.part01` through `part03`: the complete raw ZIP in manageable parts, with an ordered manifest and hashes. The reassembled archive contains every projected exogenous event and event-level DPDRF/continuous-phase aggregate, every full reset, every allocation interval, and all eight individual phase values for the plotted prefix. Remaining individual phase paths can be regenerated from the full event inputs and saved theta values.

From the repository root:

```sh
python experiments/continuous-weighted-pilot/validate.py
python experiments/matched-pdrf-pilot/assemble_raw.py --results experiments/continuous-weighted-pilot/results
python experiments/continuous-weighted-pilot/plot_results.py
```

To reproduce the pilot and three timing measurements in a separate directory:

```sh
python experiments/continuous-weighted-pilot/benchmark.py --output /tmp/dpdrf-continuous-rerun --repeats 3
python experiments/continuous-weighted-pilot/plot_results.py --results /tmp/dpdrf-continuous-rerun
```

The numerical core uses Python's standard library; figure generation uses matplotlib. Python 3.12.14 on Linux x86_64 was used. The existing matched-pilot helper supplies the identical seeded exogenous streams. CPU costs and timing-bearing file hashes vary on rerun; allocations and events should agree.

## Reference

[1] Im, S., Moseley, B., Munagala, K., and Pruhs, K., **Dynamic Weighted Fairness with Minimal Disruptions**, Proceedings of the ACM on Measurement and Analysis of Computing Systems 4(1), Article 19 (2020), DOI [10.1145/3379485](https://doi.org/10.1145/3379485). The implementation follows the [arXiv v1 full text](https://arxiv.org/pdf/2001.06841), Section 4 (Algorithm A); its multi-resource/arrival-only scope is discussed in Section 1.2.3 and Figure 1. Equal weights are a special case of its independent-weight premise.
