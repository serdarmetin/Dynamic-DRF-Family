# Initial extended-PDRF dynamic comparison

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

25 November 2026. **Historical pilot:** nearest-rounded arrivals are superseded by the [pre-extra cutoff rule](../../../experiments/pilots/reserve-search/README.md); the unreserved variant is no longer a candidate. Explicitly authorized initial experiments. Four matched 100-unit trajectories, 200 initial users, arrival rate 200, departure hazard one, original calibrated two-resource capacities at k_0 = 1.999. All four policies receive the identical 160,359 external events; all initial allocations are computed independently by their own rules. No service-guarantee failure occurred. Lifetime observations remain censored.

## Policies

1. Ordinary DPDRF control: unchanged floor arrivals, plain full PDRF, retained h, and 10% departure-utilisation-drop trigger.
2. Extended + nearest: full base PDRF followed by exactly one pass sorted by base allocated dominant shares (ID ties), giving each user at most one additional task if feasible. Arrivals round h/ds_i to nearest integer, with exact half ties rounded upward. A zero or non-fitting rounded proposal triggers a full extended recomputation.
3. Extended + nearest, reserve 7.5%: the same mechanism, but an extension task is granted only if at least 7.5% of each total resource remains afterward. The reserve constrains only extension extras, not the base PDRF allocation. Arrivals can consume the reserved capacity; this is its purpose. If base PDRF were to leave less than 7.5%, the implementation would retain that base allocation and record the case, not remove tasks to force a reserve. This exception occurred zero times in the pilot.
4. Incremental DRF with skipping: the previously agreed continuously ready non-preemptive policy, re-run as a matched control.

Both extended variants retain the underlying unrounded PDRF target h; extension extras do not raise h. The departure trigger compares usage with the actual post-extension allocation reference. No trigger parameter, session clock, capacity, workload, queueing rule or task-release model was otherwise changed.

## Results

Utilisation is observation-time weighted. Service-distribution figures use completed sessions, with user residence duration as weights for means and quantiles. The minimum is the actual minimum per-user time-averaged dominant share.

| Measurement | Ordinary DPDRF | Extended + nearest | Extended + nearest, 7.5% reserve | Incremental DRF |
| --- | ---: | ---: | ---: | ---: |
| Resource 1 utilisation | 85.924% | 95.255% | 90.972% | 99.504% |
| Resource 2 utilisation | 79.315% | 87.244% | 83.578% | 98.374% |
| Full recomputations, excluding initialization | 142 | 8,151 | 411 | Not applicable |
| Arrival-triggered recomputations | 70 | 7,916 | 329 | Not applicable |
| Departure-triggered recomputations | 72 | 235 | 82 | Not applicable |
| Minimum session-average dominant share | 0.2741% | 0.3388% | 0.3557% | 0% |
| Duration-weighted 1st percentile | 0.3900% | 0.4856% | 0.4525% | 0.2830% |
| Duration-weighted mean | 0.5510% | 0.6091% | 0.5823% | 0.7172% |
| Completed users never served | 0 | 0 | 0 | 658 |
| Incumbent task units started during recomputations | 7,577 | 34,557 | 7,803 | 0 |
| Incumbent task units stopped during recomputations | 8,578 | 38,476 | 21,253 | 0 |

The unreserved variant increases full recomputations by 57.4 times relative to ordinary DPDRF. The 7.5% reservation reduces this to 2.89 times ordinary DPDRF, or 94.96% fewer than the unreserved extension. Initial allocations and external departure removals are excluded from incumbent-change counts.

The reserved variant's utilisation gain over ordinary DPDRF is 5.05 percentage points for resource 1 and 4.26 points for resource 2. Its pooled minimum service is higher, although per-run minimum rankings between the two extended variants differ. No universal ordering of minimum service is claimed.

The reserve is not a target for every resource's utilisation. Resource-demand mix and the one-pass limit can leave additional capacity unused, especially on resource 2.

## Computational measurements

The common DPDRF-variant controller records process CPU time around each event transition, excluding external per-user service tracking and CSV writing. All three use the same exact Fraction base kernel, counters and timing boundary. Across the four trajectories, single-execution diagnostic totals were:

- Ordinary DPDRF: 0.7136 CPU seconds.
- Extended + nearest: 11.9061 CPU seconds (16.68 times control).
- Extended + nearest, 7.5% reserve: 1.0879 CPU seconds (1.52 times control).

These are single-run Python exact-arithmetic diagnostics, not replicated runtime estimates or production scheduler measurements. No computational-speed comparison with incremental DRF is reported here; its existing implementation includes a differently instrumented observer.

## Validation and limits

An independent Fraction-based oracle passes 400 full-extension cases, six exact rounding boundaries and 3,000 dynamic event transitions across the three DPDRF variants. Ordinary DPDRF and incremental DRF reproduce all four prior event hashes, utilisation results and completed-session service integrals/minima. Paired observation windows match for all 80,971 observed users. Per-user integrals conserve aggregate service in every policy/run.

This compares two combined changes (extended full allocations and nearest-rounded arrivals) with the original policy. It does not isolate their separate effects. Four fixed-workload trajectories support initial assessment, not a reserve optimum, broad parameter robustness or a new fairness theorem. The empirical 7.5% sizing estimate from old traces was only a starting point, not a predicted recomputation rate.

## Files

- `summary.json`: exact capacities, policy definitions, pooled and per-run results.
- `users.csv`: per-user service, waiting and completion status under all policies.
- `events.csv.gz`: every external event with all policies' post-event utilisation.
- `full_allocations.csv`: every full allocation, including initialization, extension extras and residuals.
- `validation.json`: independent oracle and historical-control checks.
- `extended_comparison.png`: duration-weighted service quantiles with the requested axis orientation, and individual-event utilisation.
- `raw_outputs.zip`: compressed raw users, events and full-allocation logs.

Reproduction from the repository root:

```bash
python implementations/python/run_extended.py
python obsoloted-trajectories/incremental-drf/validate_extended.py
python obsoloted-trajectories/incremental-drf/plot_extended.py
```

Total simulation/controller run wall time was approximately 48 seconds before output finalization and postprocessing. All raw records are retained.

Raw files are retained in verified split ZIP parts. Follow [assembly and extraction instructions](../README.md#raw-archives) before postprocessing. Simulation commands are reproduction instructions; starting new experiments requires explicit user confirmation.
