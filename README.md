# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. Fitting arrivals retain incumbent allocations; departures release capacity. Full allocations occur when a newcomer cannot be served at the retained target or a departure causes the configured utilization drop. The project studies utilization, per-user temporal service, computation, and task changes.

## Start here

- [26 November three-policy comparison](experiments/incremental-drf-pilot/timing-nonreset-results/README.md): non-resetting DRF added on the same capacity scales, traces and calibrated costs; high utilization persists without resets, with a different lower-end service distribution.

- [26 November capacity-scaled timing pilot](experiments/incremental-drf-pilot/timing-capacity-results/README.md): matched 1×/2×/4× capacities, calibrated scheduler time, utilization, and accumulated-service distributions.

- [26 November timing-aware pilot](experiments/incremental-drf-pilot/timing-aware-results/README.md): finite scheduling time, resetting DRF without a reserve, matched controls, and implementation limitations.

- [Model, analysis, and research roadmap](DPDRF-model.md): plain-PDRF analytical core with both triggers, transient analysis up to first service-guarantee failure, and current objectives.
- [25 November 2026 checkpoint](docs/checkpoint-2026-11-25.md): completed incremental-DRF comparisons, reserve experiments, current policy decisions, and next investigations.
- [Experiment overview](experiments/README.md): retained protocols, raw data, figures, and validation instructions.
- [Utilization in the literature and industry](docs/utilization-context.md): commercial context with different measurement assumptions, not a matched scientific benchmark.

The current experimental variant adds one extension pass with a pre-extra-share arrival cutoff. The [completed reserve refinement](experiments/incremental-drf-pilot/reserve-refinement-results/README.md) presents reserve as a **use-case-dependent parameter**, with separate utilization, controller, start, and stop regressions. Further buffer-size exploration is paused. **Use 7.5% reserve in the remaining experiments**, as agreed on 25 November 2026; deployment settings remain use-case dependent. It improves utilization over ordinary DPDRF in the pilots; non-preemptive incremental DRF still has higher utilization, while DPDRF improves the observed lower end of session-average dominant-share service. These are preliminary four-trace results at one workload/capacity setting. A computational advantage over incremental DRF is not established. The plain-PDRF analysis and experimental extensions are explicitly distinguished.

Tasks are assumed to consume their declared integer Leontief demands continuously. Utilization represents modeled consumption, not measurement of physical hardware traces. The departure trigger remains a relative decrease greater than 10% on every referenced resource. The earlier baseline runs had no observed service-guarantee failure. The [capacity sensitivity pilot](experiments/incremental-drf-pilot/capacity-sensitivity-results/README.md) found early failures at initial k = 1.001; use **initial k = 1.5** for subsequent experiments. Both 1.5 and 1.999 completed that pilot's full horizons.

The timing-aware pilot compares a different, explicitly **resetting DRF** adaptation with DPDRF. At 200 users and the baseline capacity, its single DRF fill is slightly faster than the Python extended-PDRF calculation, but buffering avoids many repeated fills. Finite computation reduces DRF utilization at the one-second session scale; at the one-minute scale the loss is small, and DRF retains higher utilization in both tested cases. This is a calibrated prototype, not a production speed claim. Task starts/stops have no execution delay in this experiment.

The follow-up [capacity-scaled pilot](experiments/incremental-drf-pilot/timing-capacity-results/README.md) fixes demands and traces while increasing initial k from 1.5 to 3 and 6. At the one-second session scale, DPDRF exceeds the resetting-DRF comparator's utilization at the tested 2× and 4× capacities; at the one-minute scale DRF retains higher utilization. This is a policy- and implementation-specific crossover, not a universal threshold. Actual residuals are measured: the extension's 7.5% rule does not reduce base PDRF allocations, and at 4× a smaller buffer is permitted.

The [non-resetting follow-up](experiments/incremental-drf-pilot/timing-nonreset-results/README.md) separates iterative assignment from reset costs. Non-resetting DRF retains about 99% utilization and incurs no scheduler-induced task stops. At 4× capacity with one-second sessions, its modeled controller occupancy is 4.86%, versus 40.02% for resetting DRF and 0.188% for DPDRF. DPDRF improves the observed lower-end accumulated-service distribution, while non-resetting DRF retains higher utilization. These are prototype policy trade-offs, not a universal DRF runtime failure or temporal max-min theorem.

## Reproduction

The numerical core uses Python's standard library; recorded runs used Python 3.12.14. Figure dependencies are in [requirements-plots.txt](requirements-plots.txt). Reports specify parameters, seeds, validation, and commands. Raw archives are stored in verified parts; follow the [incremental pilot instructions](experiments/incremental-drf-pilot/README.md#raw-archives) before using raw-data postprocessing.

Use separate output directories to preserve this checkpoint. Simulation commands document reproduction, not authorization to start another experiment: new runs require the user's explicit confirmation. Checks and postprocessing of retained results can be performed independently.
