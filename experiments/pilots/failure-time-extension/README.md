# Failure-time extension with a wall-clock limit

[Experiment overview](../../README.md) · [Model and research roadmap](../../../DPDRF-model.md)

The original low-buffer pilot's first trajectory was extended using the same fixed capacities, initial demands, and arrival, demand, and session-duration random streams. Arrival rate remains 200, departure rate per user remains 1, and initial k remains 1.999. No parameters were changed to force failure.

The execution limit was 150 seconds, within the requested three minutes. One trajectory was started. The sample would expand only if the first run failed within 30 seconds; it did not, so no additional trajectories were started.

| Measure | Result |
|---|---:|
| Wall-clock execution | 150.003 seconds |
| Simulated operating time | 192,088.869 mean-session durations |
| Arrivals | 38,427,129 |
| Departures | 38,427,143 |
| Successful full recomputations | 2 |
| Service-guarantee failures | 0 |
| Active users, observed minimum / maximum | 130 / 272 |
| Time-weighted allocated utilization, resource 1 | 61.72% |
| Time-weighted allocated utilization, resource 2 | 56.84% |

The trajectory was right-censored by the wall-clock limit. Its failure time is greater than the simulated duration observed here, but neither the actual failure time nor its expectation was measured. This is one trajectory, not a population lifetime estimate.

The two full recomputations applied four task starts and 258 task stops in total. Ordinary arrival starts and departure stops are excluded from these counts. The increasingly long allocation interval and lower allocated utilization are consistent with retaining the target after departures and lowering it at positive-allocation fit failures. The initial 13–14% residual fraction is not held constant over time.

The original run 0 was reproduced exactly through its former horizon of time 100 before this extension was saved. Allocation arithmetic remains exact; only event times and utilization integration are floating point. The engine's added wall-clock guard stops between completed events and records the unfinished interval as censored. A wall-limited rerun can stop at a slightly different simulated time depending on machine speed.

Files include the extended engine, bounded execution wrapper, every allocation interval and full attempt, run totals, and checksums. Initial demands and capacities remain in the companion static experiment.

```sh
python experiments/pilots/failure-time-extension/extend_to_failure.py --output /tmp/dpdrf-failure-time-extension-rerun --wall-seconds 150
```

The default starts with run 0 and never waits for an expanded sample to finish past the shared wall budget.

## Utilization over time

![Allocated utilization over time](results/utilization_over_time.svg)

The upper panel shows measured averages over each allocation interval, not instantaneous utilization. Its time axis is logarithmic after time 1. Interval averages are 88.01% / 81.81% before the first recomputation at t = 4.64454, 74.74% / 68.55% until the second at t = 11,154.18614, and 60.92% / 56.12% over the final unfinished interval ending at t = 192,088.86883.

The lower panels replay the same trajectory and integrate actual allocation changes into 0.25-time-unit bins: first t = 0 through 100, then a 40-unit window centered on the second recomputation. Both original recomputation times, exact multipliers, task changes, and completed-interval integrals were reproduced. These panels show within-interval fluctuations and the transition to lower utilization levels, not continuous decline throughout the run.

The replay script and raw binned integrals are retained as `plot_utilization.py`, `results/utilization_windows.csv`, and `results/utilization_replay.json`. The engine adds only an optional observation callback; it does not change allocations or random streams.
