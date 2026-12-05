# Reserve search

25 November 2026. **Historical three-level search.** The [six-level refinement](../reserve-refinement/README.md) supersedes its reserve-selection discussion. The current experiments use 7.5%; the [model](../../../DPDRF-model.md) holds the roadmap. Numerical results below retain the original comparison against ordinary DPDRF.

## Mechanism

Full allocations use base PDRF followed by one pass in ascending base allocated dominant share, tie by ID. Each user can receive at most one extra task, provided its assignment leaves the selected reserve in each total resource. Save c as the pre-extra share of the last user granted an extra task. If no extra is granted, disable newcomer extras until the next full allocation.

A newcomer first receives g_i = floor(h/ds_i). If this is zero or cannot fit, attempt a full extended recomputation. Otherwise, if g_i ds_i <= c, grant one extra task if feasible. Failure of only that extra task does not trigger recomputation; retain the feasible base allocation. Preserve the underlying unrounded h; do not replace it with a post-extra level. Both h and the cutoff are compared exactly in the integer-scaled demand space.

The reserve protects residual capacity from extension extras only, and can be consumed by subsequent arrivals. It does not reduce the base PDRF allocation. Where base PDRF leaves less than the requested reserve, record the exception and add no capacity-consuming extension tasks that would violate the reserve. Such exceptions occurred twice at 10%, and never at 5% or 7.5%. A strict unconditional reserve would require an additional rule and has not been silently imposed.

The existing 10% departure-utilisation-drop trigger, positive-service full-cycle criterion, capacity, arrival law and departure law are unchanged. Workers retain their resources until user departure or a full redistribution; individual task completions are not new release events. Allocation computation and binding remain instantaneous in simulated time.

## Common data

Four independent 100-unit traces, 200 initial users, Poisson arrival rate 200, exponential departure hazard one per user, initial k_0 = 1.999, original two-resource demand law and exact calibrated capacities. Same 160,359 external events and 80,188 completed sessions as earlier pilots. All four policies share the entire 400-unit observation period. No full-allocation service-guarantee failure occurred; lifetimes remain censored at the experiment horizon.

Unlike the earlier extended pilot, all three reserve candidates now use the agreed pre-extra-task cutoff for arrivals, not nearest-integer rounding. Therefore these three candidates are compared directly, while previous nearest-rounding results remain separate context.

## Results

Integrated utilisation is the time integral of allocated usage divided by resource capacity. Its maximum is 400 per resource over the four runs. No per-user or per-interval unweighted average is substituted. Percentages in parentheses simply divide by the common 400-unit horizon.

| Measurement | Ordinary DPDRF | 5% reserve | 7.5% reserve | 10% reserve |
| --- | ---: | ---: | ---: | ---: |
| Resource 1 integrated utilisation | 343.70 (85.92%) | 371.97 (92.99%) | 365.90 (91.48%) | 362.45 (90.61%) |
| Resource 2 integrated utilisation | 317.26 (79.31%) | 340.52 (85.13%) | 335.04 (83.76%) | 332.46 (83.12%) |
| Full recomputations, excluding initialization | 142 | 785 | 470 | 384 |
| Arrival-triggered | 70 | 694 | 409 | 331 |
| Departure-triggered | 72 | 91 | 61 | 53 |
| Controller CPU seconds | 0.6714 | 1.7802 | 1.2769 | 1.1440 |
| Controller CPU relative to control | 1.00 | 2.65 | 1.90 | 1.70 |
| Incumbent task starts + stops | 16,155 | 40,745 | 31,790 | 31,391 |
| Minimum session-average dominant share | 0.2741% | 0.3942% | 0.3883% | 0.3649% |
| Duration-weighted 1st percentile share | 0.3900% | 0.4687% | 0.4571% | 0.4468% |
| Duration-weighted mean share | 0.5510% | 0.5947% | 0.5850% | 0.5798% |
| Completed users never served | 0 | 0 | 0 | 0 |

Service means/quantiles retain the prior residence-duration weighting; each minimum is the actual minimum over completed users. Waiting is zero in all policies under the simulated instantaneous-computation assumption. Actual system startup and controller queueing latency are not measured.

For context only, the matched non-preemptive incremental DRF pilot achieved integrated utilisations 398.02 and 393.49 (99.50% and 98.37%), but a zero minimum average share and 658 completed users never served. It was not rerun for CPU comparison here.

## Interpretation

The 5% reserve is the highest-utilisation tested candidate and has the strongest pooled minimum service, but also the largest measured cost and number of incumbent changes. The 10% reserve has the lowest measured cost among extended candidates. No point dominates all others across utilisation, computation and disruption.

Moving from 10% to 7.5% gains 3.45 and 2.58 integrated resource-time units, for approximately 11.6% more controller CPU in this execution. Moving from 7.5% to 5% gains 6.07 and 5.48 units, for approximately 39.4% more CPU. With only three points there is no robustly established knee or optimal reserve.

Relative to ordinary DPDRF, the 5% candidate raises average utilisation by 7.07 and 5.82 percentage points, while the 7.5% candidate raises it by 5.55 and 4.45 points. These differences come from the same traces and duration, not unmatched workloads.

Choosing 5% would follow a utilisation-first preference among the tested candidates. Choosing 7.5% is a less costly compromise. A lower reserve or refinement grid could be investigated only after agreement; those results are not inferred or simulated here.

## Computation and validation

Same Python exact Fraction base kernel, controller, counters and process-CPU boundary across all four policies. Per-user service observers and file output are outside timing. Policy measurement order rotates across successive events. Timings are single executions per workload and implementation, not replicated production cost estimates or proof of algorithmic scaling.

Independent Fraction-based direct-model validation checks 6,000 dynamic transitions across all four policies, including 55 exact cutoff ties, 88 cases where only the extra task fails to fit, and 158 arrivals when no cutoff exists. All match. The current ordinary-DPDRF control reproduces all four historical event hashes, utilisation, full-call counts, minimum service and service integrals. All 80,971 observed users have identical observation windows across policies. Service-integral conservation is asserted in every policy/run.

## Files

- `summary.json`: definitions, exact capacities, per-run and pooled metrics.
- `validation.json`: independent oracle and historical-control checks.
- `users.csv`: per-user observed durations, service integrals, averages and completion status.
- `events.csv.gz`: all external events and each policy's post-event utilisation/recomputation counts.
- `full_allocations.csv`: distributions, pre-extra cutoffs, extension counts, residuals and reserve exceptions.
- `reserve_tradeoff.png`: utilisation and minimum-service outcomes against measured controller CPU.
- `raw_outputs.zip`: compressed raw users, events and full-allocation logs.

Reproduce from the repository root:

```bash
python experiments/pilots/reserve-search/run_reserve_search.py
python experiments/pilots/reserve-search/validate_reserve_search.py
python experiments/pilots/reserve-search/plot_reserve_search.py
```

The simulation and controller portion completed in approximately 18 seconds before final output writing and postprocessing. This is an exploratory four-trace pilot at one demand-spread/capacity setting, not a completed buffer optimization or general fairness result.

Raw files are retained in verified split ZIP parts. Follow [assembly and extraction instructions](../../../obsoloted-trajectories/incremental-drf/README.md#raw-archives) before postprocessing. Simulation commands are reproduction instructions; starting new experiments requires explicit user confirmation.
