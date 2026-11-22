# DPDRF with a 10% utilization-drop trigger

[Experiment overview](../README.md) · [Model and research roadmap](../../DPDRF-model.md)

This pilot records the departure-triggered DPDRF policy added to the original arrival-only mechanism. The original demand set, k_0 = 1.999 capacities, arrival rate 200, per-user departure rate 1, and random streams 20261123/20261124/20261125 are unchanged.

After a departure, recompute when both resources have fallen below 90% of their respective utilization immediately after the last successful full allocation. The check uses the existing allocated totals and is exact: 10 * current allocation < 9 * reference allocation for each demanded resource. Reset the references after every successful full allocation. Skip an empty system, for which there is nothing to allocate. Arrival-triggered recomputation remains in place. A failed k < 1 allocation stops observation without being applied, regardless of its trigger.

## Long-run pilot observation (finite and censored)

The simulation used a 140-second wall budget, leaving room within the requested 150 seconds for output and plotting. It did not reach service-guarantee failure.

| Measure | Result |
|---|---:|
| Simulated time, in mean-session durations | 115,736.425 |
| Arrivals | 23,153,670 |
| Departures | 23,153,658 |
| Total events | 46,307,328 |
| Arrival-triggered full recomputations | 20,879 |
| Departure-triggered full recomputations | 22,589 |
| Total successful full recomputations | 43,468 |
| Failed attempts | 0 |
| Arrival-trigger frequency per time unit | 0.180401 |
| Departure-trigger frequency per time unit | 0.195176 |
| Total recomputation frequency per time unit | 0.375578 |
| Events per full recomputation | 1065.32 |
| Duration-weighted allocated utilization, resource 1 | 85.62% |
| Duration-weighted allocated utilization, resource 2 | 78.46% |
| Mean completed allocation-interval duration | 2.6623 |
| Completed interval duration population SD | 3.5398 |
| Mean applied task operations per successful recomputation | 115.80 |

One final interval and the lifetime are right-censored. These are observations of one trajectory and are not a lifetime estimate or a stationary guarantee. The longer baseline run used a different stopping horizon, so its final utilization average should not be treated as a strictly matched comparison.

## Matched first-100-time-unit comparison

The same first 40,537 exogenous events were compared over exactly 100 time units. Because session duration is independent of allocated tasks and no failure occurred, arrivals and departures match between policies.

| Policy | Arrival triggers | Departure triggers | Resource 1 utilization | Resource 2 utilization |
|---|---:|---:|---:|---:|
| Original arrival-triggered policy | 1 | 0 | 77.27% | 71.06% |
| With 10% departure trigger | 16 | 15 | 85.93% | 79.01% |

This paired prefix directly illustrates the trade-off: improved allocated utilization with more full allocations. The additional departure trigger also increases arrival-triggered recomputation, as anticipated. It does not isolate an optimal threshold or establish that service failure has become more or less likely.

## Utilization at each event

![Post-event utilization](results/utilization_events.png)

The horizontal axis counts every arrival and departure, in order, excluding initialization. Each value is the utilization immediately after that event. There is no window averaging. The full panel includes every one of the recorded event values; points overlap at the finite resolution of the raster. The lower panel shows the first 5,000 individual post-event values as steps. Green dashed markers indicate departure-triggered recomputations; gray markers indicate arrival-triggered recomputations.

Only the first 10,000 event rows are retained as a CSV for direct inspection. Every allocation interval and full attempt is retained. The complete per-event plot was produced from in-memory exact resource totals; the remaining event values can be regenerated from the fixed inputs, seeds, and recorded event count rather than storing tens of millions of rows.

## Data, checks, and reproduction

`results/raw_outputs.zip` contains `attempts.csv`, `intervals.csv`, and `event_prefix.csv`; their SHA-256 hashes are in `results/summary.json`. `results/paired_first_100.json` records the matched-prefix comparison. The code verifies exact threshold decisions, final-task rounding, post-event feasibility, event accounting, and agreement between interval and full-run utilization integrals. `validate.py` also verifies equality with the original trajectory before the first new trigger and stopping before applying a failed allocation.

From the repository root:

```sh
python experiments/utilization-trigger-pilot/validate.py
python experiments/utilization-trigger-pilot/compare_prefix.py --output /tmp/dpdrf-paired-first-100.json
python experiments/utilization-trigger-pilot/run_policy.py --output /tmp/dpdrf-utilization-trigger-pilot-rerun --wall-seconds 140
```

For the same event prefix independent of machine speed, use `--max-events 46307328` with a sufficiently generous wall budget. This is a reproducibility instruction, not an additional run performed here. The numerical core uses the standard library; plotting uses numpy and matplotlib.

The theoretical equations in [DPDRF-model.md](../../DPDRF-model.md) now include this policy: reference-augmented states, departure reset transitions, and trigger-specific rewards and accounting. The threshold is parameterized, while this recorded experiment uses 10%. Arrival-only identities are recovered by disabling departure triggers.
