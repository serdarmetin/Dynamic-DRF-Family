# The Dynamic DRF Family

[Working manuscript](manuscript/working-draft/README.md) · [Current replay instructions](experiments/runs/spread-replication/README.md) · [Scheduler implementations](implementations/README.md)

This study compares dynamic schedulers that maintain fair allocations as users arrive and depart from a shared resource pool.

- **Catch-up DDRF** uses the minimum allocated dominant share as the newcomer's catch-up target, inheriting an outstanding target when the least-served user is still catching up. It ranks potential donors by their current allocated share.
- **Rollback DDRF** ranks donors by their share after removing one task. When the next task cannot fit, it reclaims a running task only if that task comes later in the static assignment order. With the same deterministic tie-breakers and a fixed active set during rebalancing, the settled allocation matches fresh non-skipping DRF.
- **Precomputed DDRF** computes target task counts directly, admits users from residual capacity between recomputations, and applies net task-count changes. A configurable reserve trades immediate resource occupancy for room to admit later arrivals.

## Benchmark development

The original [double-heap benchmark](experiments/runs/double-heap-benchmark/README.md) introduced incremental reclamation and superseded the non-resetting and resetting DRF comparators. The current implementation compares target-based and reverse-order DRF, both of which apply task starts and stops immediately.

The [4 December manuscript source](manuscript/draft-04.12.2026/) and the [superseded implementations, results, and supporting documents](obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md) remain available as a record of the earlier study.

## Current benchmark

The [current comparison](experiments/runs/spread-replication/README.md) replays 180 matched workloads spanning 20 fresh blocks, three demand spreads, and three capacity multipliers. The four main configurations account for 720 runs, with a separate base-capacity supplement for the 4% and 7.5% reserves. Catch-up DDRF gave completed newcomers the closest session-average allocations to Rollback DDRF at all tested capacities. Zero-reserve Precomputed DDRF also stayed close, with mean absolute per-user gaps of at most about 0.55 concurrent tasks and 0.028 percentage points of dominant share, alongside mean resource occupancy about 3–4 percentage points lower per resource. The [manuscript results](manuscript/working-draft/sections/07-results.tex) show that rare extreme task-count gaps account for most of the within-workload variance.

Wider demand spread increased task stops under all four main configurations at four times base capacity, and Catch-up DDRF had the smallest proportional increase. The [earlier 18-workload comparison](experiments/runs/dynamic-drf-comparison/README.md) remains available.

## Repository contents

| Directory | Contents |
| --- | --- |
| [`manuscript/working-draft/`](manuscript/working-draft/README.md) | Working LaTeX manuscript for Rollback, Catch-up, and Precomputed DDRF. |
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
