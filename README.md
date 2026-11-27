# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses residual capacity as a buffer for newcomers between full allocations. Fitting arrivals leave incumbent allocations unchanged; departures replenish the buffer. Arrival insufficiency or a departure-induced utilization drop triggers reallocation through net task-count changes.

The study compares DPDRF with non-resetting and release-all resetting DRF across five measures: **utilization, lower-end service, admission response, scheduler computation, and task changes**. The results characterize a trade-off whose balance depends on workload and allocation cost.

## Read the study

- [Model and analysis](DPDRF-model.md): operation, transient analysis to first service-guarantee failure, evaluation methods, and the current roadmap.
- [Unreserved catch-up](experiments/incremental-drf-pilot/unreserved-catchup-results/README.md): matched four-policy comparison isolating the reserve at two capacity scales.
- [Current numerical report](experiments/incremental-drf-pilot/sweep-batch-01/README.md): the three-policy demand-spread/capacity sweep, comparisons, and validation.
- [Service scatterplots](experiments/incremental-drf-pilot/sweep-batch-01/service-scatterplots/README.md): session-average and accumulated service, with matched axes and user cohorts.
- [Experiment index](experiments/README.md): supporting pilots, historical studies, and reproduction instructions.

## Current configuration

Two resources; fixed declared integer Leontief demands with no explicit upper task-count limit; baseline initial $k_0=1.5$; nominal 7.5% extension reserve; 10% relative departure-drop trigger. The reserve constrains extension extras, not the base allocation. Capacity multipliers and demand spread vary in the sweep.

The analytical model uses plain PDRF and instantaneous allocation. The current experiments add the one-pass extension, cutoff arrivals, and calibrated scheduler computation. Their scopes are distinguished in the model. Tasks consume their declared demands; hardware consumption and task-switch latency are not measured.

## Status and reproduction

The first sweep, scatterplots and small unreserved catch-up are complete. Heterogeneous session durations are the next evaluation; manuscript drafting starts with the model and algorithm. See the [sole roadmap](DPDRF-model.md#44-remaining-work-and-manuscript-route) for priorities. New workload experiments require explicit confirmation.

Recorded runs used Python 3.12.14. Plotting dependencies are in [requirements-plots.txt](requirements-plots.txt). Reports retain parameters, calibration, validation, and verified raw-archive parts. Use fresh output directories when reproducing experiments.
