# C scheduling implementation

Added 29 November 2026. This is a C11 port of the allocation policies and the shared finite-computation event engine. Python continues to generate workloads and analyse/plot output. No new timing calibration or comparative experiments accompany this port.

The [software design document](../design/README.md) introduces the files and their responsibilities.

## Policies

- `nrdrf`: heap-based DRF with incumbent allocations retained.
- `rdrf`: the same heap, with release-all reset when an arrival's first task cannot fit outside an ongoing fill.
- `dpdrf`: extended DPDRF with configurable reserve, including zero reserve.
- `plain`: DPDRF without the extra-task pass.

The event engine and generic accounting remain in `scheduler.c`. Each algorithm has a self-contained source/header pair: `scheduler_nrdrf.c`/`.h`, `scheduler_rdrf.c`/`.h`, `scheduler_dpdrf.c`/`.h`, and `scheduler_plain_dpdrf.c`/`.h`. The two DRF files intentionally repeat their heap-fill mechanics so each policy can be read independently. `scheduler_internal.h` defines the shared engine state and callback interface.

**Both DPDRF variants use the 10% relative departure-drop trigger.** The corresponding unwanted check was also removed from the Python reference `implementations/python/scheduling_reference.py`. Historical results are unchanged.

## Build and correctness checks

Requires a C11 compiler, Make, pkg-config and GMP development headers/library. Python 3 is needed for the adapter and checks; no plotting dependencies are required for these checks.

```sh
cd implementations/c
make
make check
make sanitize
```

The last recorded set of 140 small deterministic comparisons covered both instantaneous and finite scheduler clocks, both extension reserves, plain DPDRF, both DRF policies, queued arrivals/departures, arrivals during filling, exact event/completion ties, stale snapshots, service failure, emptying and refilling, zero coordinates, rational capacity boundaries, large exact weights, and unfinished initial allocations. Those comparisons validated the pre-split single-file implementation. The scheduler split has not yet been compiled or rechecked; the recorded result is historical, not validation of these files.

Before the scheduler split, AddressSanitizer and UndefinedBehaviorSanitizer passed the fixtures. LeakSanitizer could not run under that environment's process tracing; locally the sanitizer suite was run with `ASAN_OPTIONS=detect_leaks=0`. The current split has not been rebuilt or checked. `validation.json` preserves the prior result and marks the split as unvalidated.

## Arithmetic and data structures

Demand coordinates, task counts and resource totals use `unsigned long`, with capacity and task-count representability checks. Exact capacity fractions, scaling levels and cutoffs use GMP rationals; weight/share comparisons use GMP integers. Thus no floating-point tolerance changes floor boundaries, fit decisions or heap ties. Event times and observation integrals use `double`, matching the Python event clock.

The capacity ratio is derived exactly from the two supplied capacities. The equivalent integer weight is `max(d_1 * ratio.denominator, d_2 * ratio.numerator)`; it is proportional to the per-task dominant share. The target stored by the implementation is the allocation level in these integer-weight units, equivalent to the Python reference's target and to retaining unrounded h.

DRF uses a binary minimum heap ordered by allocated dominant share and then user ID. Full heap construction and blocked-user reinsertion use bottom-up heapification. A dense active-user index supports constant-time pool insertion/removal. Full PDRF computations iterate the active pool, not the entire historical user list. Extension ordering uses a stable merge sort over base allocated shares and makes exactly one extra-task pass. Direct admission performs no active-pool scan.

The engine preloads the externally supplied trace and retains service records for output. This observer storage is proportional to total trace size; it is distinct from active scheduler state. The engine currently accepts two resources and a nonempty initial pool, matching the retained experiment setup. Users' IDs start at zero; arriving users have consecutive fresh IDs. Counters and resource quantities must fit `unsigned long` on the build platform.

## Shared clock and dispatch rules

Arrivals/departures occur at their supplied times, including while a controller action is pending. External events precede a controller completion at an exact tie; equal-time external events retain input order. Departure resources are released immediately. Pending controller events are handled FIFO before the next DRF heap assignment. A user departing before admission receives no later allocation.

DPDRF computes from the current admitted-pool snapshot, retains existing allocations during computation, then applies decreases before increases. Departed users in a completed snapshot are ignored. New arrivals wait for event handling and use the retained level or trigger a new full computation. A failed candidate is never applied. DRF releases resources at reset initiation; arrivals during filling join without restarting it.

Supplied action costs are interpolated by current admitted population exactly as in Python. Five cost columns cover full DPDRF, one DRF heap step (including failed fits), reset preparation, DPDRF dispatch, and DRF dispatch. These are **inputs**, not timings measured by the C engine. `seconds_per_unit` scales these supplied costs; `null` selects instantaneous computation. Existing Python calibration numbers must not be presented as C measurements. New C calibration and its coverage remain to be agreed before comparative runs.

## Python handoff

`run_c.py` accepts a supplied JSON workload and writes JSON lines:

```sh
python run_c.py workload.json --states > observations.jsonl
```

A minimal workload is included as `example-workload.json`. Its artificial costs demonstrate the interface only. Input keys are `policy`, exact rational-string `capacities`, `initial_demands`, a sorted `trace` of `[time, "arrival"|"departure", user_id, [d_1,d_2]]`, `calibration.by_population`, `seconds_per_unit`, `horizon`, and optional rational-string `reserve`.

Output contains `full_completed` records with time, totals, cumulative utilisation areas and residual percentages; a `summary` with utilisation, failure/censoring endpoint, task operations, attempts, completions, controller occupancy, pending-event peak, and arrival/departure reset counts; and per-user accumulated service, session-average share, absolute waiting and completion status. An initially failed instantaneous allocation has zero observation time; utilisation and controller occupancy are `null` in that case. Optional `--states` adds detailed state records for validation; omit it for future measurements.

The C executable also accepts the adapter's text format directly on stdin: magic/version and policy, two capacities, reserve, horizon and number of cost knots, each population knot and its five costs, initial-user count and event count, initial demands, then event rows `time A|D id d_1 d_2`. See `encode()` for the exact serializer.

## Remaining work

Review and measure native C operation costs with a common timing scope, decide workload ranges and capacity treatment, and explicitly approve the redesigned experiments. Build/validation does not establish a speedup or validate previous numerical conclusions. The manuscript's experimental text and bundled historical assets have not been regenerated.

