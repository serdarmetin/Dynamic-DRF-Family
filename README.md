# Dynamic Precomputed Dominant Resource Fairness

[Working manuscript](manuscript/working-draft/README.md) · [Current replay instructions](experiments/runs/dynamic-drf-comparison/README.md) · [Scheduler implementations](implementations/README.md)

This study compares dynamic schedulers that maintain fair allocations as users arrive and depart from a shared resource pool.

- **Target-based DRF** uses the minimum allocated dominant share at the time of arrival as the newcomer's catch-up target. It ranks potential donors by their current allocated share.
- **Reverse-order DRF** ranks donors by their share after removing one task. When the next task cannot fit, it reclaims a running task only if that task comes later in the static assignment order. With the same deterministic tie-breakers and a fixed active set during rebalancing, the settled allocation matches fresh non-skipping DRF.
- **Dynamic Precomputed Dominant Resource Fairness (DPDRF)** computes target task counts directly, admits users from residual capacity between recomputations, and applies net task-count changes. A configurable reserve trades immediate utilisation for room to admit later arrivals.

## Benchmark development

The original [double-heap benchmark](experiments/runs/double-heap-benchmark/README.md) introduced incremental reclamation and superseded the non-resetting and resetting DRF comparators. The current implementation compares target-based and reverse-order DRF, both of which apply task starts and stops immediately.

The [4 December manuscript source](manuscript/draft-04.12.2026/) and the [superseded implementations, results, and supporting documents](obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md) remain available as a record of the earlier study.

## Current benchmark

The [current comparison](experiments/runs/dynamic-drf-comparison/README.md) replays 18 matched workloads at capacity multipliers of 1×, 2×, and 4×. The main comparison uses both DRF variants and DPDRF at 0% and 2% reserve. The reserve sensitivity comparison also includes 4% and 7.5%. Scheduler time rose with capacity for both DRF variants and stayed comparatively stable for DPDRF, consistent with the static capacity-scaling findings of the [PDRF study](https://github.com/serdarmetin/Precomputed-Dominant-Resource-Fairness).

## Repository contents

| Directory | Contents |
| --- | --- |
| [`manuscript/working-draft/`](manuscript/working-draft/README.md) | LaTeX manuscript for the original double-heap comparison. |
| [`implementations/`](implementations/README.md) | Dynamic DRF variants, DPDRF, the shared C timing controller, and analysis tools. |
| [`experiments/`](experiments/README.md) | Benchmark index and earlier pilot studies. |
| [`docs/`](docs/README.md) | Development notes and analyses. The [DPDRF model guide](DPDRF-model.md) documents the pre-transition model and benchmark. |
| [`obsoloted-trajectories/`](obsoloted-trajectories/README.md) | Superseded studies and preserved reproduction materials. |

## Build the working manuscript

From the repository root, with LaTeX, BibTeX, `latexmk`, `elsarticle`, and `adjustbox` installed, run:

```sh
cd manuscript/working-draft
latexmk -pdf main.tex
```
