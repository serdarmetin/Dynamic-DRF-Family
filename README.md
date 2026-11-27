# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses residual capacity as a buffer for newcomers between full allocations. Fitting arrivals leave incumbent allocations unchanged; departures replenish the buffer. Arrival insufficiency or a departure-induced utilization drop triggers reallocation through net task-count changes.

The study compares DPDRF, with reserve as a parameter including zero, against non-resetting and release-all resetting DRF across five measures: **utilization, lower-end service, admission response, scheduler computation, and task changes**. The results characterize a trade-off whose balance depends on workload and allocation cost.

## Read the study

- [Working manuscript](manuscript/README.md): complete first draft, compiled PDF, editable source, and author review guide.

- [Model and analysis](DPDRF-model.md): operation, transient analysis to first service-guarantee failure, evaluation methods, and the current roadmap.
- [Session-duration pilot](experiments/incremental-drf-pilot/duration-heterogeneity-results/README.md): matched exponential and short/long-mixture workloads, with service by duration type.
- [Current numerical report](experiments/incremental-drf-pilot/unreserved-sweep-results/README.md): complete four-policy demand-spread/capacity comparison, validation and buffer accounting.
- [Service scatterplots](experiments/incremental-drf-pilot/unreserved-sweep-results/SCATTERPLOTS.md): all four policies, session-average and accumulated service, with matched axes and user cohorts.
- [Experiment index](experiments/README.md): supporting pilots, historical studies, and reproduction instructions.


The manuscript proceeds from dynamic DRF's distributional drawbacks to plain DPDRF, the buffer–utilization trade-off, and the one-pass extension that controls the reserve. Zero reserve is a boundary setting of the extended mechanism; plain DPDRF remains a simpler lower-computation option.

## Current configuration

Two resources; fixed declared integer Leontief demands with no explicit upper task-count limit; baseline initial $k_0=1.5$; nominal 7.5% extension reserve; 10% relative departure-drop trigger. The reserve constrains extension extras, not the base allocation. Capacity multipliers and demand spread vary in the sweep.

The analytical model uses plain PDRF and instantaneous allocation. The current experiments add the one-pass extension, cutoff arrivals, and calibrated scheduler computation. Their scopes are distinguished in the model. Tasks consume their declared demands; hardware consumption and task-switch latency are not measured.

## Status and reproduction

The full four-policy sweep, scatterplots and first heterogeneous-duration pilot are complete. The complete first manuscript draft is now available. The next step is author review, starting with the model and algorithm. See the [sole roadmap](DPDRF-model.md#44-remaining-work-and-manuscript-route) for priorities. New workload experiments require explicit confirmation.

Recorded runs used Python 3.12.14. Plotting dependencies are in [requirements-plots.txt](requirements-plots.txt). Reports retain parameters, calibration, validation, and verified raw-archive parts. Use fresh output directories when reproducing experiments.
