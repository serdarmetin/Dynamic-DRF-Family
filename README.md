# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses residual capacity as a buffer for newcomers between full allocations. Fitting arrivals leave incumbent allocations unchanged; departures release capacity. Full allocations occur on arrival insufficiency or the configured departure-induced utilization drop.

The study characterizes a trade-off among **resource utilization, lower-end temporal service, scheduler computation, and task interruptions**. It compares DPDRF with both non-resetting incremental DRF and a specified resetting DRF adaptation. The contribution is conditional: buffering is useful in some operating regimes, while DRF's higher utilization can be preferable in others.

## Study frame

| Comparator | What the comparison establishes |
|---|---|
| Non-resetting DRF | Whether lower-end service gains justify DPDRF's utilization cost and incumbent task changes. Non-resetting DRF retains high utilization and has no scheduler-induced stops in the pilots. |
| Resetting DRF | Whether buffering avoids costly repeated readjustment under the agreed release-all-and-refill policy. The benefit depends on allocated task counts and event timescale. |

At 4× capacity and one-second mean sessions, the calibrated prototype reports utilization of 92.65% / 85.69% for DPDRF, 82.95% / 76.70% for resetting DRF, and 99.17% / 97.30% for non-resetting DRF. DPDRF improves the lower accumulated-service percentiles over non-resetting DRF and uses much less modeled controller work than resetting DRF. With one-minute mean sessions, resetting DRF becomes computationally affordable and provides higher utilization and stronger measured low-end service than DPDRF. These are preliminary policy-specific results, not universal rankings or production speed claims.

## Start here

- [Model, evaluation frame, and sole roadmap](DPDRF-model.md): analytical core in Sections 1–2, matched comparison design in Section 3, and consolidated argument/evidence/remaining work in Section 4.
- [Three-policy timing comparison](experiments/incremental-drf-pilot/timing-nonreset-results/README.md): current comparative results, service distributions, validation, and raw data.
- [Capacity-scaled timing pilot](experiments/incremental-drf-pilot/timing-capacity-results/README.md): fixed demands/traces at 1×, 2×, and 4× capacity.
- [Experiment index](experiments/README.md): completed protocols and historical results.
- [Reserve trade-off regressions](experiments/incremental-drf-pilot/reserve-refinement-results/README.md): utilization and separate controller/start/stop costs.

## Current settings and scope

Use two resources, baseline initial $k_0=1.5$, a 7.5% extension reserve parameter, and the 10% relative departure-drop trigger. Capacity scale is varied explicitly when studying task-assignment work. The reserve limits extension extras; it does not reduce base PDRF allocations to impose an exact buffer fraction. Measure actual residuals.

Users declare fixed integer Leontief vectors without an explicit maximum task count. Tasks continuously consume those declared vectors in the model; utilization is not measured from hardware execution traces. Arrivals and session departures are exogenous.

The original plain-PDRF analysis follows the transient process to first service-guarantee failure, without a stationary-distribution assumption. The one-pass extension/cutoff policy and finite-computation variants are distinguished explicitly; their temporal-service results are not a universal max-min theorem. The near-minimum capacity pilot did observe guarantee failures; many other runs remain censored at their horizons.

Task starts and stops are counted separately from scheduler computation. Their hardware-dependent execution latency is not modeled. Industry observations remain [commercial context](docs/utilization-context.md), separate from matched scientific benchmarks.

## Completion and reproduction

The comparative frame is settled. Remaining work is numerical resolution of the operating region, independent repetitions and uncertainty, calibration/implementation checks, alignment of formal claims with the evaluated variants, and manuscript preparation. Exact sweep settings and starts require explicit confirmation; documentation and saved-data postprocessing do not launch new experiments.

The numerical core uses Python's standard library; recorded runs used Python 3.12.14. Plot dependencies are in [requirements-plots.txt](requirements-plots.txt). Each report gives parameters, checks, commands, and verified raw-archive parts. Use fresh output directories to preserve results. The [25 November checkpoint](docs/checkpoint-2026-11-25.md) is historical, not a second current roadmap.
