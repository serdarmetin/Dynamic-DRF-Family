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

## Current checkpoint — 1 December 2026

The [second-stage report](docs/checkpoint-2026-12-01.md) records the comparator and timing corrections, the move to measured execution on the laptop, and the matched pilot's utilisation crossover. The [full experiment runner](experiments/runs/FULL-TIMING.md) is prepared. The working manuscript describes the revised design, with numerical results pending.

## Working conventions

Users declare fixed integer Leontief demand vectors, with no explicit maximum task count. Modelled consumption follows those declarations. Session endings are externally specified. Total capacity is the denominator for dominant shares and utilisation. Task execution changes are counted separately from scheduler computation; hardware switching delays are not estimated.

**Experiments, workload replays, and timing benchmarks require explicit confirmation before they start.** Reading source files and saved records does not authorise rerunning them.

Repository visibility is unchanged. Preprint publication follows completion and review of a clean study, rather than an application deadline.


