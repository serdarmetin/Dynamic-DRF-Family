# C scheduling implementation

Added 29 November 2026. This is a C11 port of the allocation policies and three C executables backed by the shared finite-computation event engine. The Python controller reuses the repository's matched workload generator and saves one JSONL file per algorithm configuration. A separate Python analysis script reads those files and produces summary tables and plots. No new timing calibration or comparative experiments accompany this refactor.

The [software design document](../design/README.md) introduces the files and their responsibilities.

## Policies

- `nrdrf`: heap-based DRF with incumbent allocations retained.
- `rdrf`: the same heap, with release-all reset when an arrival's first task cannot fit outside an ongoing fill.
- `dpdrf`: extended DPDRF, run with either 0% or 7.5% reserve.

Each algorithm source contains its own `main` and policy logic and builds to a separate executable. `scheduler.c` contains the shared event loop and generic accounting. The NRDRF and RDRF files repeat their heap-fill mechanics so each policy can be read independently. `scheduler_internal.h` defines the shared engine state and helper interface. The controller invokes NRDRF once, RDRF once, and DPDRF twice with the two reserve settings. Each run shares one generated workload and records it with the output files.

**DPDRF uses the 10% relative departure-drop trigger in both reserve runs.** The corresponding unwanted check was also removed from the Python reference `implementations/python/scheduling_reference.py`. Historical results are unchanged.

## Build and correctness checks

Requires a C11 compiler and Make. Python 3 is needed for the controller, analysis, and checks; Matplotlib is needed to generate plots. Python 3 is needed for the controller, analysis, and checks; Matplotlib is needed to generate plots.

```sh
cd implementations/c
make
make check
make sanitize
```

The last recorded set of 140 small deterministic comparisons covered both instantaneous and finite scheduler clocks, both extension reserves, both DPDRF reserve settings and both DRF policies, queued arrivals/departures, arrivals during filling, exact event/completion ties, stale snapshots, service failure, emptying and refilling, zero coordinates, rational capacity boundaries, large exact weights, and unfinished initial allocations. Those comparisons validated the pre-split single-file implementation. The executable split has not yet been compiled or rechecked; the recorded result is historical, not validation of these files.

Before the scheduler split, AddressSanitizer and UndefinedBehaviorSanitizer passed the fixtures. LeakSanitizer could not run under that environment's process tracing; locally the sanitizer suite was run with `ASAN_OPTIONS=detect_leaks=0`. The current executable layout and unchecked input parser have not been rebuilt or checked. `validation.json` preserves the prior result and marks the split as unvalidated.

## Arithmetic and data structures

Demand coordinates, task counts and resource totals use `unsigned long`; inputs are assumed to fit those types. Capacities are floored to integer resource units after scaling. Dominant shares, targets, cutoffs and buffer calculations use native `long double`. Event times and observation integrals use `double`, matching the Python event clock. Floating-point rounding can affect decisions at exact boundaries.

The per-task weight is the dominant share `max(d_1 / C_1, d_2 / C_2)`. DPDRF computes the target and buffer cutoff in these share units using `long double`.

DRF uses a binary minimum heap ordered by allocated dominant share and then user ID. Full heap construction and blocked-user reinsertion use bottom-up heapification. Each executable gets its own `work_ids` array: DRF uses it for blocked users, while DPDRF uses it for the active-user list captured at the start of a calculation. The heap is allocated only for DRF runs. A dense active-user index supports constant-time pool insertion/removal. Full PDRF computations iterate the active pool, not the entire historical user list. Extension ordering uses a stable merge sort over base allocated shares and makes exactly one extra-task pass. Direct admission performs no active-pool scan.

The engine preloads the externally supplied trace and retains service records for output. This observer storage is proportional to total trace size; it is distinct from active scheduler state. The engine currently accepts two resources and a nonempty initial pool, matching the retained experiment setup. Users' IDs start at zero; arriving users have consecutive fresh IDs. Counters and resource quantities must fit `unsigned long` on the build platform.

## Shared clock and dispatch rules

Arrivals/departures occur at their supplied times, including while a controller action is pending. External events precede a controller completion at an exact tie; equal-time external events retain input order. Departure resources are released immediately. Pending controller events are handled FIFO before the next DRF heap assignment. A user departing before admission receives no later allocation.

DPDRF computes from the current admitted-pool snapshot, retains existing allocations during computation, then applies decreases before increases. Departed users in a completed snapshot are ignored. New arrivals wait for event handling and use the retained level or trigger a new full computation. A failed candidate is never applied. DRF releases resources at reset initiation; arrivals during filling join without restarting it.

Supplied action costs are interpolated by current admitted population exactly as in Python. Five cost columns cover full DPDRF, one DRF heap step (including failed fits), reset preparation, DPDRF dispatch, and DRF dispatch. These are **inputs**, not timings measured by the C engine. `seconds_per_unit` scales these supplied costs; `null` selects instantaneous computation. Existing Python calibration numbers must not be presented as C measurements. New C calibration and its coverage remain to be agreed before comparative runs.

## Python handoff

`run_experiment.py` generates a matched workload, calls the three programs four times, and saves four JSONL files. It reuses `pilots/matched-pdrf/run_matched.py` and `experiments/failure-time-extension/run_dynamic.py` for the trace, capacities, and initial demands:

```sh
make
python run_experiment.py
python analyse_results.py ../../experiments/native-c/results
```

Each `run_XXXX` directory contains the shared `workload.json` and `nrdrf.jsonl`, `rdrf.jsonl`, `dpdrf_reserve_0.jsonl`, and `dpdrf_reserve_7p5.jsonl`. The controller defaults to instantaneous simulated controller costs. Pass `--calibration path.json` when a measured calibration table is available. `analyse_results.py` writes `summary.csv`, `users.csv`, utilisation-over-time plots, and a per-user average-share plot under `analysis/`.

A minimal workload is included as `example-workload.json`. Its artificial costs demonstrate the interface only. Input keys are `policy`, `capacities` (floored to integer units after applying the scale), `initial_demands`, a sorted `trace` of `[time, "arrival"|"departure", user_id, [d_1,d_2]]`, `calibration.by_population`, `seconds_per_unit`, `horizon`, and optional rational-string `reserve`.

Output contains `full_completed` records with time, totals, cumulative utilisation areas and residual percentages; a `summary` with utilisation, failure/censoring endpoint, task operations, attempts, completions, controller occupancy, pending-event peak, and arrival/departure reset counts; and per-user accumulated service, session-average share, absolute waiting and completion status. An initially failed instantaneous allocation has zero observation time; utilisation and controller occupancy are `null` in that case. Optional `--states` adds detailed state records for validation; omit it for future measurements.

Each C executable reads fixed-order whitespace-delimited fields from stdin: two integer capacity tokens and one reserve token in `numerator/denominator` form, horizon and number of cost knots, each population knot and its five costs, initial-user count and event count, initial demands, then event rows `time A|D id d_1 d_2`. The executable fixes the policy. The parser assumes valid, ordered input and performs no validation. See `encode()` for the serializer.

## Remaining work

Review and measure native C operation costs with a common timing scope, decide workload ranges and capacity treatment, and explicitly approve the redesigned experiments. Build/validation does not establish a speedup or validate previous numerical conclusions. The manuscript's experimental text and bundled historical assets have not been regenerated.

