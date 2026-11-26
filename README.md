# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses residual capacity as a buffer for newcomers between full allocations. Fitting arrivals leave incumbent allocations unchanged; departures release capacity. Full allocations occur on arrival insufficiency or the configured departure-induced utilization drop.

The study characterizes a trade-off among **resource utilization, lower-end temporal service, admission response time, scheduler computation, and task interruptions**. It compares DPDRF with both non-resetting incremental DRF and a specified resetting DRF adaptation. The contribution is conditional: buffering is useful in some operating regimes, while DRF's higher utilization can be preferable in others.

## Study frame

| Comparator | What the comparison establishes |
|---|---|
| Non-resetting DRF | Whether lower-end service gains justify DPDRF's utilization cost and incumbent task changes. Non-resetting DRF retains high utilization and has no scheduler-induced stops in the pilots. |
| Resetting DRF | Whether buffering avoids costly repeated readjustment under the agreed release-all-and-refill policy. The benefit depends on allocated task counts and event timescale. |

The [first sweep batch](experiments/incremental-drf-pilot/sweep-batch-01/README.md) covers three reference demand spreads and three capacity scales, with two independent replicate blocks and all three policies. At the fast timescale DPDRF exceeds resetting DRF's utilization consistently at 4× capacity; at the slower timescale resetting DRF retains higher mean utilization. Non-resetting DRF keeps high utilization but weaker lower-end service. Newcomer mean and tail response favor DPDRF in these measurements; startup response is reported separately. This is an initial operating-region map, not a universal ranking or final confidence estimate.

## Start here

- [Per-user service scatterplots](experiments/incremental-drf-pilot/sweep-batch-01/service-scatterplots/README.md): session-average and accumulated service across all tested spreads, capacities and physical timescales.
- [First sweep batch](experiments/incremental-drf-pilot/sweep-batch-01/README.md): demand-spread/capacity interaction, paired variability, response-time cohorts, and raw records.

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

Checkpoint, 27 November 2026: the first spread/capacity batch and its per-user scatterplot gallery are complete. The next substantive evaluation is heterogeneous session durations, with the design and start still to be approved. Begin manuscript drafting with the model and algorithm, then analysis, experimental design and results; review conceptual framing before detailed mathematics. Strengthen repetitions/horizons and check calibration and formal claims as needed. Keep the main presentation compact, using representative scatterplots and a grouped comparison table; detailed latency statistics remain supporting material. Multi-agent AI belongs in the Discussion as a potential application; demonstrating an allocation-to-reliability relationship is a separate study. Exact sweep settings and starts require explicit confirmation; documentation and saved-data postprocessing do not launch new experiments.

The numerical core uses Python's standard library; recorded runs used Python 3.12.14. Plot dependencies are in [requirements-plots.txt](requirements-plots.txt). Each report gives parameters, checks, commands, and verified raw-archive parts. Use fresh output directories to preserve results. The [25 November checkpoint](docs/checkpoint-2026-11-25.md) is historical, not a second current roadmap.
