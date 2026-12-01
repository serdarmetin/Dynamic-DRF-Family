# Dynamic Precomputed Dominant Resource Fairness

[**Read the manuscript (PDF)**](manuscript/working-draft/main.pdf) · [LaTeX source](manuscript/working-draft/main.tex) · [Benchmark results](experiments/runs/revised-execution-results/README.md)

Dynamic Precomputed Dominant Resource Fairness (DPDRF) adapts PDRF to users who arrive and depart. It uses residual capacity to admit newcomers while retaining incumbent allocations. When a full reallocation is needed, it computes the target directly and applies only the task-count changes. An optional reserve trades some resource utilisation for fewer full reallocations.

The manuscript compares DPDRF at 0% and 7.5% reserve with non-resetting and resetting DRF. It measures resource utilisation, time to first service, distribution of service, scheduler computation, and task-allocation changes under matched workloads.

## Repository structure

| Directory | Contents |
| --- | --- |
| [`manuscript/`](manuscript/working-draft/) | Working paper, LaTeX sections, figures, and tables. |
| [`implementations/`](implementations/) | Scheduler implementations. The manuscript benchmarks use the [C schedulers and controller](implementations/emulated%20timing/c/). |
| [`experiments/runs/`](experiments/runs/) | Benchmark runner, workload definitions, execution-environment results, and the [matched laptop comparison](experiments/runs/full-timing-laptop-1s/). |
| [`pilots/`](pilots/) | Exploratory studies that informed the benchmark design and parameter choices. |
| [`docs/`](docs/) | Model notes, analysis, and development history. |
| [`obsoloted-trajectories/`](obsoloted-trajectories/) | Earlier experimental designs and results retained for reference. |

## Benchmark data and reproduction

The [execution-environment results](experiments/runs/revised-execution-results/) contain the per-trial aggregates used to report the main comparison. The [raw run directories](experiments/runs/revised-execution-results/run/) contain 55 workload definitions and 220 trials. Each workload directory has a `workload.json`, four scheduler output files (`.jsonl.gz`), and their corresponding summaries. The per-user records support the manuscript’s service-distribution scatter. The archive includes both the one-second and one-minute workload mappings. The manuscript’s main comparison uses the one-second mapping.

See the [timing runner instructions](experiments/runs/FULL-TIMING.md) to replay the workload matrix on Linux. The runner builds the C schedulers and records the run manifest. Scheduler execution times depend on the host and can affect the observed utilisation.
