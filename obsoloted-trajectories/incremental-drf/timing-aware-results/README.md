# Timing-aware resetting-DRF pilot

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

26 November 2026. This is an exploratory simulator with calibrated Python costs, not a production runtime benchmark. It implements the event-during-computation design agreed in the discussion. No broad workload sweep or heterogeneous-duration experiment is included.

## Workload and policies

Two matched 10-unit prefixes of the existing traces; 200 identical initial demand vectors per trace, reference demand center 0.5/spread 0.15, Poisson arrivals 200/unit, exponential sessions of mean one unit, initial k = 1.5, fixed calibrated two-resource capacities. Exact capacities, initial demands, trace hashes, and per-run results are in summary.json. All variants see the same exogenous sessions, including users who depart before service. No guarantee failure occurred.

DPDRF uses the existing one-pass extension, 7.5% protected reserve, pre-extra cutoff arrival rule, and 10% departure reference drop. Fitting admissions take a modeled dispatch time. A full calculation uses the current processed pool; incumbents run during computation. At completion, departed users' assignments are discarded, decreases precede increases, and references are reset to actual applied resource totals. Pending arrivals are processed FIFO and may trigger a further calculation. The old fixed-demand, instantaneous-computation analysis is not asserted for this delayed/snapshot variant.

DRF has no reserved buffer. A non-fitting newcomer when filling is inactive triggers release of all allocations and a new fill from zero. An arrival during filling joins the heap between steps without causing another reset. Feasible assignments are applied individually as their modeled computation completes. Non-fitting users are skipped; once all candidates are blocked, filling ends. Departures physically release resources immediately, and blocked users become candidates again. The 10% departure trigger applies outside filling, with its reference reset after a full reset/fill finishes. Ordinary incremental filling does not reset that reference. Recorded external events take priority at exact completion-time ties. No anticipatory fairness trigger or service-history compensation is included.

Both controllers serialize dispatch and allocation work; external departures physically release resources immediately even while the controller is busy. Waiting arrivals may leave before their dispatch. Task execution/binding costs are zero; starts and stops are counted separately from scheduling work. Physical resources are not assumed frozen during a DRF fill.

## Timing calibration

The same Python process measured 30 repeated full calculations at populations 100, 200, and 400, with proportionally scaled capacities. It measured average DRF heap/fit step cost, including failed-fit steps, heap initialization, and approximate dispatch costs. Between those populations costs are interpolated linearly. Calibration is stored in calibration.json. This is a microbenchmark cost model; it does not measure a production scheduler, GPU switching, concurrent-core performance, cache effects, OS scheduling delays, or a complete controller implementation.

At 200 users, the median extended-PDRF full calculation was **1.104 ms**. A DRF heap/fit step averaged **1.046 microseconds**, with **837 steps** to fill this initial pool: approximately **0.875 ms**, plus **0.007 ms** for heap initialization. Thus this pilot does not show that a single PDRF calculation is faster at this small population. Any total work reduction primarily comes from avoiding repeated fills.

Three timing conditions replay the same traces: zero computation cost, one simulation unit interpreted as one second (200 arrivals/s; one-second mean residence), and one unit interpreted as 60 seconds (3.33 arrivals/s; one-minute mean residence). The zero-cost condition is a limiting control, not a physical workload. This is an explicit change of time scale, not new demand generation or a claim that either mapping describes a particular deployment.

## Results

All rows cover two 10-unit traces, with no failure or early horizon. Utilization is integrated over all assignment completions and external events, not estimated from external-event snapshots.

| Timing | Policy | R1 utilization | R2 utilization | Controller busy | Full reset/recompute attempts | Scheduler task stops |
|---|---|---:|---:|---:|---:|---:|
| Zero cost | DPDRF | 92.36% | 84.80% | 0.0000% | 28 | 1,230 |
| Zero cost | Resetting DRF | 99.95% | 93.13% | 0.0000% | 4,033 | 2,531,749 |
| 1 second/unit | DPDRF | 92.36% | 84.79% | 0.2088% | 28 | 1,230 |
| 1 second/unit | Resetting DRF | 94.61% | 88.01% | 18.2812% | 3,304 | 2,073,260 |
| 60 seconds/unit | DPDRF | 92.36% | 84.80% | 0.0035% | 28 | 1,230 |
| 60 seconds/unit | Resetting DRF | 99.84% | 93.02% | 0.3672% | 4,022 | 2,524,818 |

![Utilization and modeled controller occupancy](timing_comparison.png)

At one second/unit, DRF loses about 5.34/5.12 percentage points of utilization relative to its own zero-cost control. DPDRF changes by less than 0.003 points. DRF nevertheless retains higher utilization on both resources: 94.61%/88.01%, against 92.36%/84.79%. Controller occupancy is 18.28% versus 0.209%; the controller does not develop a substantial pending-event queue. At 60 seconds/unit, DRF's utilization loss is about 0.108/0.105 points and its controller occupancy is 0.367%, so no important utilization limitation is established at this slower scale.

Mean absolute first-service waits among served, completed users (including zero waits) are 0.118 ms for DPDRF versus 0.316 ms for resetting DRF at one second/unit, and 0.117 ms versus 0.278 ms at 60 seconds/unit. One very short DPDRF initial session departed before initialization completed in the one-second mapping; all other completed sessions were served. No resetting-DRF completed user went unserved. Instantaneous admission guarantees must not be carried over unchanged to this finite-computation model.

Task starts excluding initialization, respectively DPDRF/DRF, are 12,400/2,084,915 at one second/unit and 12,400/2,537,049 at 60 seconds/unit. External-departure stops are stored separately and excluded from scheduler-stop counts. The reset-all DRF policy intentionally interrupts all incumbent task units on a reset; DPDRF applies net differences. This policy difference directly contributes to the large switching-count gap. It is not a lower bound on every interruptive DRF implementation: a DRF implementation calculating in the background and applying net changes would be a different comparator.

The short pilot isolates an effect, not a practical superiority claim. We have evidence of much less repeated controller work under buffering, but neither a single-fill speed advantage at 200 users nor a DRF throughput failure. Increasing event rate, population, task counts, or cost coefficients would require an explicitly justified further experiment. No hardware-specific switch cost is inferred.

## Validation and reproduction

The zero-cost DPDRF runs exactly match the prior cutoff policy's utilization integrals, final occupancy, and recomputation counts on both prefixes. The focused validator checks independent frozen-pool DRF filling, occupancy conservation, arrivals/departures during a computation, departure without service, service-integral accounting, and positive utilization loss during a finite DRF fill. Fraction-based full allocations and integer occupancy maintain feasibility. The final DPDRF application releases decreases before applying increases; this ordering is at the same simulated instant and leaves the recorded integrals and counts unchanged.

From the repository root:

```sh
python implementations/python/check_scheduling.py
python obsoloted-trajectories/incremental-drf/run_timed.py --output /tmp/dpdrf-timed-new
```

The runner refuses to overwrite an existing directory. Calibration is repeated when running anew, so exact timed trajectories can vary with measured runtimes. Saved calibration.json and both trace files specify the recorded run. Zero-cost trajectories are deterministic. summary.json and comparison.csv include postprocessed pooled metrics; these do not alter raw trajectories.

Raw user records, external-event snapshots and both trace files are preserved in raw_outputs.zip parts with SHA-256 checksums. Reassemble using the existing assemble_raw.py with --results pointing here, then extract raw_outputs.zip. Snapshot logs deliberately omit individual DRF grant completions; summary utilization comes from the internal controller clock, so those logs alone must not be integrated as if occupancy were constant between external events. summary.json, calibration.json, validation.json and comparison.csv are stored directly.
