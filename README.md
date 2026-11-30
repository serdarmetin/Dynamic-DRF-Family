# Dynamic Precomputed Dominant Resource Fairness

DPDRF adapts PDRF to a changing user pool. Residual capacity serves as an admission buffer: newcomers can receive tasks without changing incumbent allocations, while departures replenish the buffer. Full reallocations use precomputation and apply only task-count differences. A one-pass extension provides a configurable reserve, including the zero-reserve boundary.

The study examines **resource utilisation, lower-end service, admission response, scheduler computation, and task allocation changes**. Its comparison policies are non-resetting DRF and release-all resetting DRF. The central question is how the cost of readjusting allocations changes the balance among these measures.

## Start here

- [Problem definition, preliminaries, and mechanisms](DPDRF-model.md).
- [Plain-policy arrival–departure analysis](docs/plain-policy-analysis.md).
- [Current roadmap](ROADMAP.md): the sole active work plan.
- [Software design](implementations/code-documentation/README.md): files and their responsibilities.
- [Working manuscript and source organisation](manuscript/working-draft/README.md).
- [Parameter-development pilots](pilots/README.md).
- [Experiment archive and correction status](experiments/README.md).
- [Backtracked experimental trajectories](obsoloted-trajectories/README.md).
- [Literature notes](docs/literature-notes.md).

## Current checkpoint — 28 November 2026

The current manuscript narrative covers the abstract, introduction, system model, plain DPDRF, arrival–departure analysis, extension, discussion, and conclusion. Related work remains to be written, and the numerical evaluation is being redesigned.

The unwanted departure-induced reset has been removed from the Python DRF comparator. A [C implementation](implementations/simulated%20timing/c/README.md) now provides the policies and shared event engine, with 140 deterministic comparisons against corrected Python. Native C timing calibration, timing-coverage review and replacement comparative measurements remain pending. Historical results have not been rerun.

The one-minute/common-time-scaling condition has been removed from the revised study. New experiments will vary arrival rate and mean session duration separately, with ranges chosen in relation to measured algorithm execution times. Capacity treatment and the complete protocol remain to be agreed.

The author's uploaded draft is now the [working manuscript](manuscript/working-draft/README.md), with separate related-work and conclusion files and consolidated back matter. The [AI-generated initial draft](manuscript/ai-generated-initial-draft/README.md) is archived separately. Existing numerical results, tables, plots, and calibrations remain dated development records, not replacement evidence for the corrected comparator and revised design.

## Working conventions

Users declare fixed integer Leontief demand vectors, with no explicit maximum task count. Modelled consumption follows those declarations. Session endings are externally specified. Total capacity is the denominator for dominant shares and utilisation. Task execution changes are counted separately from scheduler computation; hardware switching delays are not estimated.

**Experiments, workload replays, and timing benchmarks require explicit confirmation before they start.** Reading source files and saved records does not authorise rerunning them.

Repository visibility is unchanged. Preprint publication follows completion and review of a clean study, rather than an application deadline.


