# DPDRF second-stage checkpoint — 1 December 2026

**Historical checkpoint.** This records the state of the project on 1 December 2026.

## What the first stage revealed

Reviewing the [AI-generated initial draft](../../manuscript/ai-generated-initial-draft/README.md) against the [software documentation](../../implementations/code-documentation/README.md) exposed two issues that mattered for the comparison. The DRF comparator could reset after a departure-induced utilisation drop, adding work and changes to incumbent allocations beyond the intended policy. That trigger was removed from DRF and retained for DPDRF. The earlier timing method also relied on premeasured operation costs and interpolation. Linear interpolation between input-size knots assumes linear scaling within each interval. That assumption is theoretically inconsistent as a common cost model because operations have different complexity profiles. For example, a heap update scales logarithmically in heap size, while a pass through the users scales linearly. Those differences, together with unstable measured timings, made it difficult to choose reliable knots and obtain stable estimates. The earlier implementations, measurements and draft are retained as development records.

## From timing tables to measured execution

The revised design uses a hybrid simulation/emulation architecture. The controller simulates the workload clock and event trace, and the C schedulers execute their operations directly. An initial version used a separate controller thread and an independent timer. Reviewing the implementation showed that policies reach operation boundaries at different frequencies. Boundary checks and timing instrumentation could therefore change when events were delivered relative to scheduling work.

The current [single-thread implementation](../../implementations/emulated%20timing/c/README.md) measures each scheduler operation and advances workload time by that duration. Events due during the operation are handled at its completion. When there is no runnable scheduling work, the controller advances directly to the next workload event. Those advances contribute to elapsed user waiting, including NRDRF resource waiting, and scheduler computation is measured separately. The per-user records distinguish arrival-processing delay, scheduling wait and resource wait. In the [laptop pilot](../../obsoloted-trajectories/timing-pilot/20261201T001815Z-l1ifr3k4/summary.json), all 26,484 wait records passed the consistency checks.

Each timed operation starts immediately before the corresponding scheduler work and ends when that work returns:

| Operation | Boundary |
|---|---|
| DRF reset preparation | One complete reset preparation, before incremental filling starts. |
| DRF heap step | One heap selection, its feasibility check, and any one-task assignment. |
| DRF decisions | One arrival-processing step or one pass that reconsiders blocked users. |
| DPDRF target calculation | One complete calculation of the target allocation. |
| DPDRF allocation work | One pass preparing capacity commitments, or one application of an allocation change to an individual user. |
| DPDRF decisions | One arrival or departure decision. Any full target calculation it triggers is timed separately. |

The controller checks for due events after the closing timestamp. This puts event polling, workload-clock bookkeeping and output outside the timed operation. Their wall-clock cost does not advance workload time. The two timestamp reads still introduce a measurement cost. We characterise it by timing an empty interval with the same wrapper. This is the only quantity measured in advance for the timing methodology. The archived pilots used raw durations. The updated runner measures the baseline at the start of each scheduler process and subtracts it from each live duration, with a floor of zero, before advancing workload time.

## Moving timing runs to the laptop

We moved the full timing run to the local laptop to measure scheduler operation times more precisely. The laptop gives us more control over the background processes that can interrupt short measurements. We used the empty timing intervals to compare background timing noise across the two environments. Typical clock-reading costs were similar, but the largest observed interval was about 50 µs on the laptop versus 2.60 ms in the execution environment. These are observations from short benchmarks. The laptop's repeated scheduler pilot also gave similar aggregate timings across three repeats. The [full runner](../../experiments/runs/FULL-TIMING.md) is prepared for 144 main trials and 64 session-duration trials. The pilot is the evidence reported here.

## An unplanned utilisation crossover

We replayed the laptop's saved pilot workload in the execution environment using the same scheduler revision and configurations, with three repeats per environment. The environment completed scheduling work faster. RDRF gained about eight percentage points of utilisation on each resource, while both DPDRF configurations changed by less than one percentage point per resource.

| Policy | Laptop utilisation, resources 1 and 2 | Execution-environment utilisation, resources 1 and 2 |
|---|---|---|
| RDRF | 87.6%, 82.0% | 95.9–96.0%, 90.0–90.2% |
| DPDRF, 0% reserve | 96.4%, 89.3% | 96.4%, 89.3% |
| DPDRF, 7.5% reserve | 91.6–92.1%, 84.9–85.3% | 92.1%, 85.3–85.4% |

Reserved DPDRF used both resources more heavily than RDRF on the laptop. The order reversed in the faster environment. We did not select the trace to produce this crossover. It happened to place RDRF in a range where faster response after resets reduced the time spent refilling enough to change utilisation appreciably. The measured response depends jointly on the work required by the policy and the speed of execution relative to workload events. DPDRF was less sensitive over this range. A slower machine or a shorter interval between workload events could also make its delays consequential.

The three repeats on each machine share one trace. The execution-environment CPU model, topology and available memory were not recorded during the replay. Keep the results by environment, and capture specifications with any fresh replay before making a hardware-specific comparison.
