# Dynamic Precomputed Dominant Resource Fairness

[**4 December arXiv submission source**](manuscript/draft-04.12.2026/) · [DPDRF model guide](DPDRF-model.md) · [Working manuscript](manuscript/working-draft/README.md) · [Double-heap benchmark](experiments/runs/double-heap-benchmark/README.md) · [Experiment index](experiments/README.md)

Dynamic Precomputed Dominant Resource Fairness (DPDRF) adapts PDRF to users who arrive and depart. It uses residual capacity to admit newcomers while retaining incumbent allocations. When a full reallocation is needed, it computes the target directly and applies only the task-count changes. An optional reserve trades some resource utilisation for fewer full reallocations.

The 4 December manuscript and its DRF/rDRF benchmark document the earlier stage of the study. On 6 December 2026, the benchmark was superseded by a matched comparison of double-heap DRF and DPDRF. See the [benchmark transition note](obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md).

The [DPDRF model guide](DPDRF-model.md) brings together the system model, allocation policies, and the benchmark findings that explain the scheduling trade-offs.

## Repository structure

| Directory | Contents |
| --- | --- |
| [`manuscript/`](manuscript/) | Submission source, working manuscript, and earlier drafts. |
| [`implementations/`](implementations/) | Scheduler implementations. The current DPDRF implementation uses the [C schedulers and controller](implementations/emulated%20timing/c/). |
| [`experiments/`](experiments/README.md) | Experiment index and pilot studies. |
| [`experiments/pilots/`](experiments/pilots/) | Exploratory studies that informed the benchmark design and parameter choices. |
| [`docs/`](docs/README.md) | Model notes, analysis, and development history. |
| [`obsoloted-trajectories/`](obsoloted-trajectories/) | Earlier experimental designs and results retained for reference. |

## Build the submission source

From the repository root, run the following with LaTeX, BibTeX, `elsarticle`, and `adjustbox` installed.

```sh
cd manuscript/draft-04.12.2026
latexmk -pdf main.tex
```

## Earlier benchmark data and reproduction

The [6 December benchmark archive](obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md) indexes the original scheduler sources, workload definitions, saved outputs, and reproduction instructions for the 4 December manuscript.
