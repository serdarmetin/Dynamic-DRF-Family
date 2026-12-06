# Dynamic Precomputed Dominant Resource Fairness

[**4 December manuscript source (arXiv submission withdrawn)**](../../../manuscript/draft-04.12.2026/) · [DPDRF model guide](DPDRF-model.md) · [Working manuscript](manuscript/working-draft/README.md) · [Experiment index](experiments/runs/README.md)

Dynamic Precomputed Dominant Resource Fairness (DPDRF) adapts PDRF to users who arrive and depart. It uses residual capacity to admit newcomers while retaining incumbent allocations. When a full reallocation is needed, it computes the target directly and applies only the task-count changes. An optional reserve trades some resource utilisation for fewer full reallocations.

The manuscript compares DPDRF at 0% and 7.5% reserve with non-resetting and resetting DRF. It measures resource utilisation, time to first service, distribution of service, scheduler computation, and task-allocation changes under matched workloads.

The [DPDRF model guide](DPDRF-model.md) brings together the system model, allocation policies, and the benchmark findings that explain the scheduling trade-offs.

## Repository structure

| Directory | Contents |
| --- | --- |
| [`manuscript/`](manuscript/) | Submission source, working manuscript, and earlier drafts. |
| [`implementations/`](implementations/) | Scheduler implementations. The manuscript benchmarks use the [C schedulers and controller](implementations/emulated%20timing/c/). |
| [`experiments/runs/`](experiments/runs/README.md) | Benchmark runner, workload definitions, measured results, and replay instructions. |
| [`experiments/pilots/`](experiments/pilots/) | Exploratory studies that informed the benchmark design and parameter choices. |
| [`docs/`](docs/README.md) | Model notes, analysis, and development history. |
| [`obsoloted-trajectories/`](obsoloted-trajectories/) | Earlier experimental designs and results retained for reference. |

## Build the submission source

From the repository root, run the following with LaTeX, BibTeX, `elsarticle`, and `adjustbox` installed.

```sh
cd manuscript/draft-04.12.2026
latexmk -pdf main.tex
```

## Benchmark data and reproduction

The [execution-environment results](experiments/runs/revised-execution-results/) contain the per-trial aggregates used to report the main comparison. The [raw run directories](experiments/runs/revised-execution-results/run/) contain 55 workload definitions and 220 trials. Each workload directory has a `workload.json`, four scheduler output files (`.jsonl.gz`), and their corresponding summaries. The per-user records support the manuscript’s service-distribution scatter. The archive includes both the one-second and one-minute workload mappings. The manuscript’s main comparison uses the one-second mapping.

See the [timing runner instructions](experiments/runs/FULL-TIMING.md) to replay the workload matrix on Linux. The runner builds the C schedulers and records the run manifest. Scheduler execution times depend on the host and can affect the observed utilisation.
