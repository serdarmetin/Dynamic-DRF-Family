# Non-resetting DRF with finite scheduling time

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

26 November 2026. This authorized follow-up adds non-resetting DRF to the existing matched capacity/timing pilot. No new demand vectors, workload traces, or timing calibrations were generated. The saved calibrations for each capacity and the same two 10-unit trace prefixes are reused exactly. The earlier DPDRF and resetting-DRF results are reused, not rerun.

## Policy

After the initial fill, non-resetting DRF never reduces an incumbent allocation. A non-fitting newcomer waits in the eligible pool; departures release the user's entire allocation and wake blocked candidates. Filling selects the least current allocated dominant share, skips non-fitting users, and charges the same calibrated heap/fit-step time as the resetting comparator. Arrivals join between assignment steps. Both arrival and departure full-reset triggers are disabled. Task execution/binding latency is zero; external-departure stops are counted separately. This is the same non-preemptive policy as the original incremental comparator, now with scheduling time on the simulated clock.

The implementation changes one explicit reset-enabled flag in the shared timing controller. The default remains the previous resetting behavior. Pending-event dispatch, initial filling, integer feasibility, tie order, event-completion order, and calibration interpolation are otherwise unchanged.

## Utilization and controller work

One-second mean sessions correspond to 200 arrivals/s. Each row covers the same two 10-unit traces and completed-user cohort.

| Capacity | Policy | R1 utilization | R2 utilization | Modeled controller busy | Scheduler-induced task stops |
|---|---|---:|---:|---:|---:|
| 1× | DPDRF | 92.36% | 84.79% | 0.209% | 1,230 |
| 1× | Resetting DRF | 94.61% | 88.01% | 18.281% | 2,073,260 |
| 1× | Non-resetting DRF | 99.53% | 99.19% | 4.308% | 0 |
| 2× | DPDRF | 92.04% | 85.04% | 0.190% | 2,002 |
| 2× | Resetting DRF | 89.92% | 83.29% | 27.054% | 3,695,098 |
| 2× | Non-resetting DRF | 99.28% | 98.55% | 4.546% | 0 |
| 4× | DPDRF | 92.65% | 85.69% | 0.188% | 2,557 |
| 4× | Resetting DRF | 82.95% | 76.70% | 40.016% | 6,014,165 |
| 4× | Non-resetting DRF | 99.17% | 97.30% | 4.861% | 0 |

![Three-policy utilization and controller comparison](nonreset_comparison.png)

Non-resetting DRF retains higher utilization than both alternatives across these capacities. Its modeled controller occupancy grows only modestly, from 4.31% to 4.86%, rather than the reset comparator's 18.28% to 40.02%. There are no full recomputations after initialization and no scheduler-induced stops. The prior utilization collapse is therefore associated with the chosen release-and-refill policy, not an unavoidable consequence of iterative assignment alone. The controller does not develop a sustained pending-event backlog in these runs.

These controller figures are calibrated Python cost-model outputs, not production speed measurements or an algorithmic lower bound. In particular this implementation reconsiders blocked candidates after resource release. Heap selection is logarithmic, but event cost may include many feasibility checks and multiple task grants. A more optimized implementation could change controller occupancy. Task switching uses a separate cost model and is not assigned hardware-dependent latency here.

With one-minute mean sessions (3.33 arrivals/s), non-resetting DRF retains high utilization and its modeled controller occupancy is below 0.09%. Resource-wise rankings are not uniform: at 4× capacity resetting DRF has slightly higher R1 utilization (99.37% versus 99.20%), while non-resetting DRF has higher R2 utilization (97.43% versus 92.04%). comparison.csv contains all nine non-resetting conditions, including zero-time controls; all_policies.csv joins them with the previously saved DPDRF/resetting-DRF data.

## Waiting and accumulated service

Waiting is the ordinary absolute time to first service among served, completed users, including zero waits. Users departing unserved are reported separately. Sessions keep their exogenous departure clocks while waiting. Each condition has 4,028 completed users across the two traces.

| Capacity | Mean wait: one-second sessions | Departed unserved | Mean wait: one-minute sessions | Departed unserved |
|---|---:|---:|---:|---:|
| 1× | 12.24 ms | 51 | 0.722 s | 45 |
| 2× | 5.75 ms | 25 | 0.344 s | 25 |
| 4× | 4.99 ms | 23 | 0.299 s | 23 |

These mean waits remain small in the tested regimes; they do not establish a general responsiveness failure. The unserved sessions are part of the service distribution, not omitted from fairness measures.

![Accumulated-service distributions at 4× capacity](nonreset_service.png)

The plots use equally weighted completed users and J_i, the time integral of allocated dominant share; they are not duration-weighted percentiles or terminal-share comparisons. They show the lower 90% of each distribution. Initial users are included and identified; right-censored users are retained separately in the raw records. At 4× capacity with one-second sessions, DPDRF's fifth-percentile accumulated service is 84.9% higher than non-resetting DRF, its tenth percentile 39.9% higher, and its median 2.47% higher. For one-minute sessions those gains are 82.6%, 36.9%, and 2.01%, respectively. Thus a lower-end service advantage persists even when DRF's computational burden is modest. This is an empirical distributional trade-off, not a theorem of temporal max-min optimality.

The strict minimum is zero for both policies in the one-second case: one initial DPDRF user departs before initialization completes, while multiple non-resetting-DRF users depart without service. At the one-minute scale DPDRF has positive service for all completed users in these traces, whereas non-resetting DRF still has zero-service users. A single minimum does not describe the entire distribution.

The three-policy interpretation is: non-resetting DRF preserves incumbent work and high utilization but gives less service to the lower end; resetting DRF corrects incumbent allocations but incurs repeated fill and switch costs under the agreed release-all rule; DPDRF occupies a different utilization/service/controller-cost trade-off. This does not establish that fairness necessarily requires this particular DRF reset policy or that every interruptive DRF implementation has the same cost.

## Validation and reproduction

All six zero-time non-resetting runs (two traces at each capacity) match the original independent Incremental implementation in final per-user allocations, resource occupancy, and integrated utilization. Trace hashes and completed-user counts match the saved comparison. Every timed run has zero reset attempts and zero scheduler stops. Service-integral identities and integer feasibility checks passed. The focused validator additionally checks saturation and departures with resetting disabled.

From the repository root:

```sh
python implementations/python/check_scheduling.py
python obsoloted-trajectories/incremental-drf/run_timed_nonreset.py --output /tmp/dpdrf-nonreset-new
```

The runner refuses to overwrite existing results and reuses the saved calibrations. Both raw user records and external-event snapshots are archived in verified raw_outputs.zip parts; reassemble with the existing assemble_raw.py --results pointing here, then extract. The original workload traces and calibration files remain in timing-aware-results and timing-capacity-results. No hardware switch costs or further workload sweeps were introduced.
