# Initial low-buffer recomputation pilot

[Experiment overview](../README.md) · [Model and research roadmap](../../DPDRF-model.md)

This pilot tests the previously calibrated k_0 = 1.999 configuration. Its initial residual fractions are 13.93% and 13.47% on the two resources. It is a low-initial-buffer scenario from the first static experiment, not an established worst case over all workloads or capacity settings.

## Protocol

| Parameter | Setting |
|---|---:|
| Resources | 2 |
| Initial users | Same 200 declared demand vectors as the static pilot |
| Initial k | 1.999 |
| Arrival process | Poisson, rate 200 per time unit |
| Session durations | Independent exponential, departure rate 1 per user |
| Mean session duration | 1 time unit |
| Observation horizon | 100 time units per run |
| Independent trajectories | 32 |
| Master seed | 20261123 |

The arrival rate matches the initial expected departure intensity of 200 users. This is a provisional balanced-churn setting, expressed in mean-session time units; it is not calibrated to an online server trace.

Incoming declared demands follow the same reference-grid generation law as the static pilot: reference capacity 10,000 per resource, normal-shaped profile center 0.5 and spread 0.15, a uniformly chosen reference dominant resource, and an independent uniform smaller demand on the other resource. Capacities and their calibrated ratio remain fixed for the whole run. We do not regenerate demands to enforce a particular realized dominant share or rebalance capacity after arrivals.

All initial users receive independent exponential residual lifetimes. Arrivals, demands, and durations use separate random streams; their run-specific seeds are in `results/runs.csv`. Session durations are independent of task allocations. Plain PDRF is used, with no heuristic extension.

At each arrival, compute its count from the retained target. Serve it from the residual only if that count is positive and the whole bundle fits. Otherwise compute full PDRF for the active set plus newcomer. Apply a successful allocation through task-count differences; stop before applying an allocation with k < 1. Departures release all tasks and retain the target. Allocations, targets, floor operations, and resource-feasibility decisions use exact integer or rational arithmetic. Event times and integrated utilization use floating-point arithmetic.

## Results

| Quantity | Observed result |
|---|---:|
| Total observed time | 3,200 mean-session time units |
| Arrivals | 638,961 |
| Full recomputation attempts | 33 |
| Successful recomputations | 33 |
| Failed attempts | 0 |
| Buffer-served arrivals | 638,928 (99.9948%) |
| Attempts per observed time unit | 0.0103125 |
| Attempts per 100 observed time units | 1.03125 |
| Observed time divided by attempts | 96.97 |
| Pooled duration-weighted utilization, resource 1 | 75.95% |
| Pooled duration-weighted utilization, resource 2 | 69.71% |
| Mean applied task operations per successful recomputation | 135.79 |

Thirty-one runs had one recomputation and one run had two. Initializations are excluded. The observed frequency is a finite-horizon ratio, not a stationary rate or an estimate of the reciprocal of a fully observed mean waiting time.

A run-cluster bootstrap with 2,000 resamples gives a descriptive 95% percentile interval of approximately [0.0100, 0.01094] attempts per time unit. There are only 32 independent trajectories and one with an additional recomputation, so this is preliminary uncertainty information, not a general workload guarantee.

## Allocation-interval variation and censoring

| Quantity | Mean | Population SD | Median |
|---|---:|---:|---:|
| 33 completed interval durations | 6.906 | 12.645 | 3.164 |
| Resource 1 utilization in completed intervals | 87.82% | 4.05 percentage points | 88.51% |
| Resource 2 utilization in completed intervals | 83.29% | 4.70 percentage points | 82.57% |

Every run ends with a right-censored interval: 32 allocation intervals are still running at time 100. Their observed ages average 92.879 time units, with median 96.874. These are incomplete intervals, not completed waiting times. The completed-only duration mean is biased toward intervals that ended during observation and should not be reported as the overall expected reallocation interval.

The ratio 3,200/33 = 96.97 is exactly reciprocal to the observed attempt frequency. It includes time spent in the unfinished intervals and is therefore distinct from the completed-only mean of 6.906. Without censoring, complete-interval count divided by their total duration would be reciprocal to their mean duration. Censoring prevents applying that identity to the completed-only subset and the whole observation horizon together.

Duration-weighted utilization over all observed time is lower than utilization averaged across completed intervals. The long unfinished intervals contribute most observed time and must not be excluded from utilization measurement.

No lifetime reaches service-guarantee failure in this pilot. All 32 lifetimes are right-censored at 100; the mean lifetime and utilization over a complete lifetime have not been estimated.

## Interpretation

At these settings, the initial low residual fraction accommodates almost all arrivals without a new full allocation. This is a direct observation of residual capacity serving as an arrival buffer. It is not an isolated causal estimate of buffer size, since only one capacity configuration is tested here.

The buffer is not held at 13–14% throughout the runs. Departures return resources while leaving allocations and the target unchanged. When a positive proposed allocation fails to fit, a successful full PDRF recomputation must lower the old target: the old continuous target would require at least the infeasible rounded allocation. There were no zero-task proposals in these runs, so this decreasing-target argument applies to every observed recomputation. Later departures can then leave more residual capacity and less allocated utilization. The very low recomputation count must be interpreted alongside the 75.95% and 69.71% observed-time utilization and the long unfinished intervals.

This pilot neither measures actual hardware consumption nor compares runtime with an implemented fresh-PDRF baseline. Utilization means allocated resource capacity integrated over time. Script wall time is recorded for reproducibility, not as an allocation-algorithm benchmark.

## Validation and retained data

`validate.py` checks hand-computable fractional rounding, successful allocation, failure of positive service, zero-task fallback, and stopping without applying the failed allocation. The trajectory code checks resource feasibility at every event, arrival and population accounting, and agreement between sums of interval and whole-run durations and utilization integrals.

- `run_dynamic.py`: simulator and aggregation code.
- `validate.py`: focused correctness checks.
- `results/runs.csv`: every run's seeds, event counts, task-operation totals, utilization integrals, and censoring indicator.
- `results/intervals.csv`: every completed and unfinished allocation interval, buffer endpoints, duration, and utilization integral.
- `results/attempts.csv`: every recomputation attempt, its exact k, incoming demand, success indicator, and applied task changes.
- `results/summary.json`: parameters, aggregates, uncertainty summary, source-data hashes, and output checksums.

Individual ordinary events are regenerated from the stored seeds and code; the raw interval and attempt outcomes are retained. The fixed input demands and exact capacities are in the [static capacity-to-buffer pilot](../capacity-buffer-pilot/README.md). The summary records their SHA-256 hashes.

From the repository root:

```sh
python experiments/low-buffer-recomputation-pilot/validate.py
python experiments/low-buffer-recomputation-pilot/run_dynamic.py --output /tmp/dpdrf-low-buffer-recomputation-pilot-rerun
```

The simulator uses Python's standard library. The default source-data location is the sibling `capacity-buffer-pilot/results` directory. No further simulations or parameter changes are implied by this report.
