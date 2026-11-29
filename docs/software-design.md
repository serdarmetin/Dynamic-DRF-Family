# DPDRF software design

**Status:** first draft for review, 29 November 2026.  
**Implementation examined:** repository revision `b25ec1b5a3fc4dd507077e625b7abb86bd7b9437`.

This document describes the committed scheduling code and its interfaces. Pending design decisions are listed in Section 10; they are not silently treated as implemented behaviour. The [model](../DPDRF-model.md) defines the allocation problem and the [roadmap](../ROADMAP.md) governs experimental work.

## 1. Purpose and scope

The software compares dynamic resource-allocation policies under identical declared demands, capacities, arrivals and departures. It must distinguish allocation decisions, simulated scheduling delay, accumulated service, and task starts/stops.

Python prepares complete workload files before execution. Each C scheduler processes the same supplied workload independently. Python subsequently reads the outputs for analysis and plots. These stages do not need to execute concurrently or follow physical arrival times.

The current implementation is a two-resource simulator, not a deployment controller. It assumes fixed integer per-task Leontief demands, no declared upper task limit, and externally determined session endings. Allocated tasks continuously consume their declared bundles. Hardware task-switch delays, migration, checkpointing and actual hardware consumption traces are outside the implementation.

## 2. Components and source files

| Component | Current location | Responsibility |
|---|---|---|
| Workload preparation | Python experiment scripts under `experiments/` | Construct demands, capacities and ordered event traces; save parameters and seeds |
| Input adapter | [`implementations/c/run_c.py`](../implementations/c/run_c.py) | Serialise a supplied JSON workload, invoke C, decode JSON-line output |
| Scheduler and event engine | [`implementations/c/scheduler.c`](../implementations/c/scheduler.c) | Maintain users/resources, execute policies and advance the simulation clock |
| Exact allocation arithmetic | GMP operations inside `scheduler.c` | Compute levels, integer counts and share comparisons without floating-point rounding decisions |
| Observation | `advance()`, `touch()`, `change()`, `full_record()`, `finish()` | Integrate utilisation/service and record operations and completion status |
| Python reference | [`run_timed.py`](../experiments/incremental-drf-pilot/run_timed.py) and its imports | Provide the corrected reference event/policy behaviour |
| Correctness checks | [`implementations/c/check.py`](../implementations/c/check.py) | Compare deterministic C and Python executions |
| Build | [`implementations/c/Makefile`](../implementations/c/Makefile) | Build C11 code with GMP and compiler warnings; offer check/sanitizer targets |
| Analysis and presentation | Python analysis/plotting scripts under `experiments/` | Summarise saved observations and produce tables/figures |

The C components are logical responsibilities within one source file. They are not yet separate libraries or translation units. Existing experiment scripts are historical entry points; they are not an approved specification for the redesigned sweeps.

## 3. Workload and output contracts

### 3.1 Workload input

| JSON field | Meaning and constraints |
|---|---|
| `policy` | `plain`, `dpdrf`, `nrdrf` or `rdrf` |
| `capacities` | Two positive exact rational strings, in absolute resource units |
| `initial_demands` | Nonempty list of nonnegative integer pairs; each pair has a positive coordinate |
| `trace` | Ordered rows `[time, kind, id, [d_1,d_2]]`, with kind `arrival` or `departure` |
| `reserve` | Extension parameter beta, an exact rational in `[0,1)`; default `3/40` |
| `horizon` | Positive finite simulated endpoint |
| `calibration.by_population` | Positive, ordered population knots containing the five action costs in Section 7 |
| `seconds_per_unit` | Positive conversion scale; `null` selects zero computation time |

Initial user IDs are `0,...,n_initial-1`; arrivals receive consecutive fresh IDs. A departure must identify a user whose external session has started and has not already ended. Event times are finite, nonnegative and nondecreasing. Equal-time events retain their input order. Departure demand fields do not change the stored demand.

The adapter serialises the `DPDRF_C_V1` text protocol: version/policy, capacities, reserve, horizon/cost-knot count, cost rows, initial-user/event counts, initial demands, and event rows. Rational strings avoid accidental decimal-to-binary changes in capacities. The executable reads stdin and emits JSON lines on stdout; input errors are written to stderr with a nonzero exit status.

The adapter currently captures the entire output and imposes a 30-second subprocess timeout. These are implementation limits to revisit before longer runs, not scientific stopping rules.

### 3.2 Outputs

| Record type | Contents |
|---|---|
| `full_completed` | Completion time, resource totals, cumulative utilisation integrals and residual percentages |
| `summary` | Observed endpoint, failure/initialisation status, utilisation, attempts/completions, task-operation counters, DRF steps, controller occupancy and peak pending events |
| `user` | Demand, per-task dominant share, arrival/end, integrated tasks/share, session-average share, first-service waiting, zero-service duration, terminal allocation and completion/censoring flags |
| `external`, `completion` | Optional detailed states enabled by `--states`, for correctness inspection |

Observation is over the actual endpoint returned by the engine. Users still present at that endpoint are censored, not treated as departed. An initial instantaneous failure has zero observation duration; utilisation and controller occupancy are then `null`. `never_served` and a null first-service waiting value distinguish unserved users from users with zero waiting.

## 4. State and data structures

| Structure or field | Role |
|---|---|
| `User` | Absolute demand pair, exact share weight, current/candidate task counts, membership flags and lazy service integrals |
| `User.live` | The external session is currently present, including arrivals awaiting controller handling |
| `User.pool` | The user has entered the scheduler's admitted demand pool |
| `active[]`, `position`, `pooln` | Dense admitted-user index; insertion and swap-removal avoid a full user-list scan |
| `heap[]` | DRF binary minimum heap ordered by `(tasks * weight, user ID)` |
| `blocked[]` | DRF entries whose next task failed to fit; existing tasks remain assigned |
| `events[]`, `index` | Immutable externally supplied event stream and next event position |
| `queue[]`, `qhead`, `qtail` | FIFO of external events awaiting controller handling |
| `order[]`, `snapshot_n`, `candidate` | Snapshot membership/order and candidate counts for one pending full DPDRF computation |
| `used[]`, `reference[]`, `limit[]` | Actual allocated quantities, last successful full-allocation references, and integer capacity floors |
| `target`, `cutoff`, candidate equivalents | Retained unrounded allocation level and optional extension threshold, in integer-weight units |
| `action`, `done`, `action_id` | At most one pending controller action and its simulated completion time |
| `filling`, `resetting`, `initial`, `wake`, `failed` | DRF filling/reset status, startup, blocked-entry reconsideration and DPDRF termination status |

External presence and admitted-pool membership are deliberately distinct. A newcomer has zero tasks before admission; a departure can remove a user before her queued arrival is handled. Such an arrival is subsequently ignored.

Departed DRF entries may remain in the heap or blocked list until reconsidered. Membership checks prevent their assignment; historical IDs are never reused. On departure the resource totals are reduced, while the user's last task count is retained in the historical record as the terminal allocation.

The engine allocates user-record capacity of `n_initial + event_count`, preloads the trace and retains records for output. Total simulator memory therefore grows with the workload history. Active scheduler structures and observation storage must be distinguished when reporting space costs.

For fixed resource count, the structural operation counts are:

| Operation | Work, excluding observation and input/output |
|---|---|
| Direct DPDRF admission or ordinary departure | Constant number of resource/arithmetic operations; no active-list iteration |
| Full plain PDRF | Linear in admitted snapshot size |
| Full extended PDRF | Linear passes plus `O(n log n)` share comparisons |
| DRF heap selection/reinsertion | `O(log H)` comparisons, where H is heap size including stale entries |
| DRF reset | Linear in admitted users for release and heap construction |
| DRF wake after release | Linear in the combined eligible/blocked entries being heapified |

These are operation counts. GMP operand sizes affect actual arithmetic costs; exact rational computation is not claimed to have constant bit cost. A whole DRF fill additionally depends on how many successful and failed assignment steps it performs.

## 5. Allocation arithmetic and policies

### 5.1 Arithmetic correspondence

Demand coordinates and all resource-fit tests remain in absolute resource units. Conceptually, full PDRF uses

```math
ds_i=\max_r\frac{d_{ir}}{R_r},\qquad
S_r=\sum_i\frac{ds^{\ast}}{ds_i}d_{ir},\qquad
k=\min_{r:S_r>0}\frac{R_r}{S_r},\qquad
h=k\,ds^{\ast},\qquad
p_i=\left\lfloor\frac{h}{ds_i}\right\rfloor.
```

The implementation represents proportional shares using exact integer weights. If `R_1/R_2=a/b` in lowest terms, then

```math
w_i=\max(bd_{i1},ad_{i2}),\qquad ds_i=\frac{w_i}{aR_2}.
```

Its stored `target` is `h * a * R_2`; thus `proposal(target, weight)` returns exactly `floor(h/ds_i)`. `candidate_k` is `target/max(weight)`. These are implementation representations of the same scaled-bundle calculation. Neither k nor h is rounded before computing each user's final count.

GMP integers/rationals determine share ordering, scaling and rounding. Resource coordinates, counts and totals use `unsigned long`; event times and observational integrals use `double`. Capacity floors and proposed task counts are checked for representability, and fit checks use division to avoid overflowing a proposed bundle multiplication. Inputs, counters and total task operations must remain within the machine-word range; not every aggregate counter increment has an overflow check.

### 5.2 Plain and extended DPDRF

Full plain PDRF fails the service-guarantee test when `k < 1`. A successful computation supplies base counts and a new retained level. Extended DPDRF orders users once by base allocated dominant share and ID, then makes one pass, granting at most one additional task per user when every resulting total is at most `(1-beta) R_r`. Base counts are not reduced to force an exact reserve.

The extension stores the pre-extra allocated share of the last successful extra recipient as `cutoff`. A newcomer first proposes `floor(h/ds_i)`. A zero or non-fitting base proposal triggers a full computation. Otherwise, the newcomer may receive one extra if her base share does not exceed the cutoff and that extra physically fits. Failure of only the extra does not trigger recomputation. Plain DPDRF has no extra pass or cutoff. Zero reserve is a setting of the extension, not another algorithm.

Successful full DPDRF computations apply decreases before increases. Incumbents retain their tasks while the computation is pending; only surviving snapshot users receive the candidate. New arrivals are handled separately after completion. Reference totals are replaced by the actual totals after applying the surviving allocation. A failed allocation candidate is never applied.

The committed departure rule remains a strict relative drop exceeding 10% on **every resource with a positive reference total**, provided users remain:

```math
C_r<0.9C_r^{\mathrm{ref}}.
```

Direct admissions and ordinary departures retain the stored level, cutoff and reference totals. If the pool empties, the last successful level and references remain available for later arrivals. Initially empty workloads are not supported by the current executable.

### 5.3 DRF policies

Each DRF step removes the least allocated dominant-share user from the heap, attempts one task, and reinserts her with the updated share on success. Ties favour lower IDs. A failed fit moves the entry to the blocked list; it does not remove the user's existing allocation or terminate assignment to other eligible users.

Non-resetting DRF retains incumbent tasks until departure. Resetting DRF uses the same mechanism but releases all existing tasks when an arrival's first task cannot fit outside an ongoing fill. Reset preparation rebuilds the heap from zero allocations. Arrivals during filling join the heap without restarting that fill. Blocked entries are reconsidered after releases using bottom-up heapification. **Neither DRF policy uses the DPDRF departure-drop reset.**

## 6. Event ordering and lifecycle

There is one logical controller. Each main-loop iteration first dispatches available controller work, then advances to the earliest external event, controller completion or observation horizon.

| Transition | Immediate effect | Controller effect |
|---|---|---|
| External arrival | Register session and zero allocation; enqueue event | Later admit directly, insert into DRF heap, or initiate full computation |
| External departure | Integrate final service; release all assigned resources; remove admitted membership | Enqueue departure handling; later test DPDRF trigger or wake DRF filling |
| Full DPDRF completion | Apply surviving candidate or mark failure | Successful completion installs new level/cutoff/references |
| DRF reset completion | Rebuild eligible heap from admitted users | Continue one-task filling |
| DRF step completion | Grant one task if still admitted and feasible, otherwise block/ignore | Continue event dispatch or heap filling |
| Horizon | Integrate to horizon and stop | Leave unfinished computation unfinished; censor surviving sessions |

At an exact external-event/controller-completion tie, the external event is processed first. At an exact horizon tie, observation stops before processing that event or completion. Equal-time external events follow file order. Pending external events are dispatched FIFO before another DRF heap step. A step already being computed is not preempted by a later zero-share arrival.

A DRF full fill finishes when the eligible heap is exhausted after pending events have been handled. Blocked users may remain. It has no prescribed periodic endpoint. Initialisation follows the same computation-clock rules as later operation; DRF grants before that first fill finishes are counted as initial starts, including grants to arrivals joining that fill.

DPDRF stops at the first failed full service-guarantee computation. DRF does not implement the same k-based failure test and can leave users unserved. Comparing policy results over a common horizon or a DPDRF failure endpoint requires an explicit experimental convention.

## 7. Computation clock and measurement boundaries

The simulator's elapsed time is not the wall-clock duration of the executable. It computes a pending action's result in program execution and schedules its simulated application using an externally supplied cost. It then processes all earlier timestamped events. This permits offline execution without concurrent Python generation or real-time waiting.

The five cost inputs are:

| Input | Action |
|---|---|
| `full_dpdrf_seconds` | One full DPDRF snapshot computation, currently shared by plain and extended modes |
| `drf_step_seconds` | One DRF selection/fit/possible reinsertion step |
| `drf_reset_seconds` | Reset preparation |
| `dpdrf_dispatch_seconds` | DPDRF controller event handling |
| `drf_dispatch_seconds` | DRF controller event handling |

Costs are interpolated linearly between population knots and scaled proportionally outside them, using at least population one. `run_c.py` converts seconds to simulation units; instantaneous mode supplies zero costs. These interpolation choices are inherited implementation behaviour, not established runtime laws.

Controller occupancy integrates time while a controller action is pending. It is distinct from measured process CPU time and excludes hardware execution changes. Current external-event processing, observer work and logging do not receive separate simulated cost charges; heap rebuilding on a wake also has no dedicated cost input. Reset releases and full-allocation application need their timing coverage reviewed. A plain/extended distinction is also needed before claiming mode-specific calibrated costs. Native C calibration must resolve these boundaries rather than reuse Python timings or treat total replay runtime as scheduler-only time.

## 8. Observation and operation accounting

Resource utilisation is integrated lazily between changes as `used_r/R_r`. Per-user task service is integrated when the allocation changes or the session ends; multiplying by per-task dominant share yields accumulated dominant-share service. Session-average share divides by observed duration. Zero-task time and absolute first-service waiting are recorded separately.

`initial_starts` counts startup task grants. `starts_excluding_initial` counts later grants. `scheduler_stops` counts scheduler-induced removals; `departure_stops` counts tasks released by session endings. These count task units, not changed users, heap operations or measured hardware context switches. DPDRF counts net changes, preserving unaffected tasks; a DRF reset counts the release of all incumbent tasks and subsequent new grants.

`full_attempts` and cause counters exclude initialisation; `full_completions` includes successful initial filling. A DRF step counter can include a completed step for a user who departed before completion. `max_pending_events` counts the queued backlog, excluding an event already removed from the FIFO for handling. These conventions must accompany comparisons.

## 9. Invariants and verification

Resource totals equal allocations of externally present users and never exceed capacity floors. Counts are nonnegative integers; live pool members occur once in the dense active index. Successful DPDRF candidates have `k >= 1`; only final user counts are rounded. Snapshot completion does not resurrect departed users. Heap ordering uses exact allocated share and ID. Observer integration advances before resource/count changes.

The recorded validation comprises 140 deterministic comparisons with corrected Python, checking external/completion states, full-allocation records, utilisation integrals, per-user service and operation counts. It covers both clock modes, policy variants, both reserve settings, failures, stale snapshots, ties and incomplete startup. Address/undefined-behaviour sanitizer checks passed; LeakSanitizer was unavailable under the execution environment's process tracing. See [`validation.json`](../implementations/c/validation.json).

These checks establish agreement on the recorded fixtures, not a proof of every implementation path, native performance measurements or results for redesigned workloads. This design-document task does not run checks, calibration or experiments.

## 10. Pending decisions

| Topic | Current position |
|---|---|
| Buffer-linked departure trigger | Proposed alternative: `C_ref_r - C_r > beta R_r` on positive-reference resources; no pilot results and no replacement of the committed 10% rule |
| Zero-reserve trigger | Under that proposal, any departure producing a positive loss on every relevant resource could trigger; boundary behaviour needs review |
| Native timing | Agree measured operations, mode-specific costs, interpolation/extrapolation and platform before calibration |
| Experimental parameters | Agree initial population, demand law/spread, arrival rate, session law, capacity treatment, horizon and repetitions |
| Comparison endpoint | Specify common windows and failure/censoring treatment consistently across policies |
| Long-run interface | Review full-output buffering, 30-second adapter timeout, retained observer history and machine-word limits |
| Output provenance | Define the revised run manifest, including workload/calibration hashes, source revision, compiler flags, trigger and policy parameters |

The configurable trigger prepared locally is not part of the examined committed interface. Its earlier correctness checks exercised the default rule; alternative-trigger behaviour and pilots remain pending. Defaults and experimental conclusions must not change solely because an alternative is described here.

Implementation changes should update this document alongside source and validation records. Experiment approval remains separate from documenting or implementing a design.
