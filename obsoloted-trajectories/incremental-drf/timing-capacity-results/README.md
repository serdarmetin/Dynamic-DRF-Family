# Capacity scaling with finite scheduling time

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

26 November 2026. Follow-up pilot authorized after the initial timing-aware comparison. Demand vectors and event traces are fixed; only capacity scale changes. The 1× baseline reuses the saved timing-aware pilot. New runs at 2× and 4× each use the same two 10-unit traces and the same three timing conditions. No broad population/duration sweep is included.

## Meaning of the capacity parameter

The baseline initial k = 1.5 is 50% above the capacity at which plain PDRF guarantees a full subcycle. Multipliers 1, 2, and 4 give initial k = 1.5, 3, and 6. This guarantee threshold is not the physical minimum for assigning one task per user. Capacity ratios and all demand ratios ds*/ds_i remain unchanged; normalized dominant shares shrink as capacity grows.

Both policies retain the timing-aware design: DRF has no reserve and releases all incumbent allocations at a reset, while arrivals during filling join without another reset. DPDRF computes against a snapshot while incumbents run, then applies net changes. External departures release resources immediately. Controller calculations take calibrated Python process time; task execution changes have no latency and are counted separately. See the [baseline protocol](../timing-aware-results/README.md) for event order and limitations.

The 7.5% reserve rule limits extension extras only. It does not reduce a base PDRF allocation to force an exact buffer fraction. At 4×, every one-second DPDRF post-full record has at least one resource with less than 7.5% residual; this is permitted by the existing policy. At 2× none do. Capacity scaling therefore changes both the number of assignments and the actual buffer. Zero-cost controls at each capacity help distinguish timing loss from each policy's allocation level.

## Fixed-pool calibration at 200 users

Costs were calibrated again on the same machine/process implementation for each capacity. Differences of a few percent in step times are measurement variation, not an established capacity effect on per-step complexity.

| Capacity | Initial k | DRF heap/fit steps | Estimated full DRF time | Full extended-PDRF time |
|---|---:|---:|---:|---:|
| 1× | 1.5 | 837 | 0.882 ms | 1.104 ms |
| 2× | 3 | 1493 | 1.632 ms | 1.053 ms |
| 4× | 6 | 2796 | 3.162 ms | 1.036 ms |

The DRF estimate includes heap initialization and successful/failed-fit steps. PDRF still performs one pass over users plus one sorted extension pass. The task count changes without a proportional increase in PDRF work. These are Python prototype costs, not production performance guarantees.

## Utilization and controller occupancy

Both traces complete their 10-unit horizons at every setting. Each row pools the same observation duration. One second/unit means 200 arrivals/s and a one-second mean session; 60 seconds/unit means 3.33 arrivals/s and a one-minute mean session.

| Capacity | Seconds / unit | DPDRF R1 / R2 | Resetting DRF R1 / R2 | DPDRF busy | DRF busy | DPDRF attempts | DRF resets |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1× | 1 | 92.36% / 84.79% | 94.61% / 88.01% | 0.2088% | 18.28% | 28 | 3304 |
| 1× | 60 | 92.36% / 84.80% | 99.84% / 93.02% | 0.0035% | 0.37% | 28 | 4022 |
| 2× | 1 | 92.04% / 85.04% | 89.92% / 83.29% | 0.1898% | 27.05% | 26 | 2933 |
| 2× | 60 | 91.94% / 84.92% | 99.66% / 92.47% | 0.0033% | 0.61% | 28 | 4010 |
| 4× | 1 | 92.65% / 85.69% | 82.95% / 76.70% | 0.1883% | 40.02% | 27 | 2382 |
| 4× | 60 | 92.58% / 85.65% | 99.37% / 92.04% | 0.0031% | 1.11% | 27 | 3992 |

![Capacity, utilization, and controller occupancy](capacity_timing.png)

At the one-second scale, DPDRF overtakes resetting DRF on both resources at the tested 2× setting, and the gap grows at 4×. This locates a crossover between tested 1× and 2× capacity settings, not an exact crossover value or a universal threshold. At the one-minute scale DRF retains higher utilization throughout. Its controller is not overwhelmed: pending-event queues stay at most one event in these DRF runs. The loss is largely repeated release-and-refill downtime, not an inability to process arrivals. Longer filling also admits more arrivals during a fill, reducing reset frequency; the simulation includes that compensating effect.

Against DRF's own zero-time controls, its utilization loss increases with capacity. Full zero-time values are in comparison.csv. DPDRF's actual buffer is not fixed at exactly 7.5%; avoid interpreting the comparison as purely a change in arithmetic cost with all allocations unchanged.

## Accumulated dominant-share service

Each completed user has equal weight. Waiting and filling intervals count as zero or partial service. J_i is the time integral of allocated dominant share over the user's observed complete residence. Both methods have 4,028 completed users per scenario; initial users and right-censored users are identified in the raw records. Values are in simulation time units, so comparing policies within a timing/capacity setting requires no conversion.

![Lower-half accumulated-service distributions](capacity_service.png)

At 4× capacity and one-second sessions, DPDRF's accumulated-service percentiles exceed resetting DRF by 32.4% at the first percentile, 12.9% at the fifth, 10.7% at the tenth, and 12.6% at the median. This is distributional evidence, not a universal temporal max-min guarantee. The strict DPDRF minimum remains zero because one initial user departs during initialization; no completed DRF user goes unserved. At the one-minute scale, DRF has higher first-, fifth-, tenth-percentile and median service at 4×. fairness.csv retains minima and quantiles for all conditions. Larger capacity therefore does not establish a scale-independent fairness advantage.

Task starts and scheduler stops are stored in comparison.csv. The release-all DRF rule produces many more switches; that difference is partly built into the agreed policy, not an unavoidable property of every DRF implementation. No hardware switching latency is inferred.

## Validation, source, and raw data

Exact capacity multipliers, identical trace hashes, equal completed-user cohorts, no guarantee failure, and the original zero-cost DPDRF oracle checks passed. The focused validate_timed.py tests still pass. Source changes add a capacity-multiplier argument and record post-full residuals; the allocation rules are unchanged. Per-full records were moved from summary JSON into full_allocations.csv.gz after execution, without changing numerical values. The baseline was reused, not rerun. Recalibrated costs have small measurement variation; broader statistical runtime validation remains open.

Run the shared runner with --capacity-multiplier 2 or 4 and a fresh --output directory. Baseline code and demand calibration are unchanged. Raw user/event/full-allocation records and both exogenous traces for each new scale are stored in this directory's verified raw_outputs.zip parts. Reassemble using the existing assemble_raw.py --results pointing to this directory, then extract. The existing baseline raw files remain in timing-aware-results. Summary/calibration/validation files for each scale are directly readable. All reports retain the finite-computation model's assumptions; the original instantaneous analytical bounds are not silently applied.
