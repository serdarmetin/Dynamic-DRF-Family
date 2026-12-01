# DPDRF second-stage checkpoint — 1 December 2026

## What the first stage revealed

Reviewing the [AI-generated initial draft](../manuscript/ai-generated-initial-draft/README.md) against the [software documentation](../implementations/code-documentation/README.md) exposed two issues that mattered for the comparison. The DRF comparator could reset after a departure-induced utilisation drop, adding work and changes to incumbent allocations beyond the intended policy. That trigger was removed from DRF and retained for DPDRF. The earlier timing method also relied on premeasured operation costs and interpolation. Unstable timings and differences in how scheduler operations scale made those estimates unsuitable as the basis for the revised comparison. The earlier implementations, measurements and draft are retained as development records.

## From timing tables to measured execution

The revised design combines a simulated workload clock with real execution of the C schedulers. An initial version used a separate controller thread and an independent timer. Reviewing the implementation showed that policies reach operation boundaries at different frequencies. Boundary checks and timing instrumentation could therefore change when events were delivered relative to scheduling work.

The current [single-thread implementation](../implementations/emulated%20timing/c/README.md) measures each scheduler operation and advances workload time by that duration. Events due during the operation are handled at its completion. When there is no runnable scheduling work, the controller advances directly to the next workload event. Those advances contribute to elapsed user waiting, including NRDRF resource waiting, and scheduler computation is measured separately. The per-user records distinguish arrival-processing delay, scheduling wait and resource wait. In the [laptop pilot](../experiments/runs/timing-pilot/20261201T001815Z-l1ifr3k4/summary.json), all 26,484 wait records passed the consistency checks.

## Moving timing runs to the laptop

We chose the local laptop for the full timing run. Empty timing intervals had similar typical costs on the laptop and in the execution environment, but the largest observed interval was about 50 µs on the laptop versus 2.60 ms in the environment. These are observations from short benchmarks. The laptop's repeated scheduler pilot also gave similar aggregate timings across three repeats. The [full runner](../experiments/runs/FULL-TIMING.md) is prepared for 144 main trials and 64 session-duration trials. The pilot is the evidence reported here.

## An unplanned utilisation crossover

We replayed the laptop's saved pilot workload in the execution environment using the same scheduler revision and configurations, with three repeats per environment. The environment completed scheduling work faster. RDRF gained about eight percentage points of utilisation on each resource, while both DPDRF configurations changed by less than one percentage point per resource.

| Policy | Laptop utilisation, resources 1 and 2 | Execution-environment utilisation, resources 1 and 2 |
|---|---|---|
| RDRF | 87.6%, 82.0% | 95.9–96.0%, 90.0–90.2% |
| DPDRF, 0% reserve | 96.4%, 89.3% | 96.4%, 89.3% |
| DPDRF, 7.5% reserve | 91.6–92.1%, 84.9–85.3% | 92.1%, 85.3–85.4% |

Reserved DPDRF used both resources more heavily than RDRF on the laptop. The order reversed in the faster environment. We did not select the trace to produce this crossover. It happened to place RDRF in a range where faster response after resets reduced the time spent refilling enough to change utilisation appreciably. The measured response depends jointly on the work required by the policy and the speed of execution relative to workload events. DPDRF was less sensitive over this range. A slower machine or a shorter interval between workload events could also make its delays consequential.

The three repeats on each machine share one trace. The execution-environment CPU model, topology and available memory were not recorded during the replay. Keep the results by environment, and capture specifications with any fresh replay before making a hardware-specific comparison.
