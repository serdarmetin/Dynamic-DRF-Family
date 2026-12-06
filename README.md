# Dynamic Precomputed Dominant Resource Fairness

[Working manuscript](manuscript/working-draft/README.md) · [Benchmark and replay instructions](experiments/runs/double-heap-benchmark/README.md) · [Scheduler implementations](implementations/README.md)

This study compares two ways to maintain fair allocations as users arrive and depart from a shared resource pool. **Double-heap DRF** grants or reclaims one task at a time using heaps ordered by allocated dominant share. A one-task tolerance limits exchanges, with priority for users awaiting first service. **Dynamic Precomputed Dominant Resource Fairness (DPDRF)** computes target task counts directly, admits users from residual capacity between recomputations, and applies net task-count changes. Its configurable reserve trades immediate utilisation for room to admit later arrivals.

## What changed on 6 December 2026

We developed double-heap DRF as a stronger benchmark for the study. It can respond to a blocked newcomer by reclaiming individual tasks from high-share users and reconsidering the allocation after each change. That superseded the previous non-resetting and resetting DRF benchmark variants. We revised the manuscript, implementation, and evaluation around this benchmark to give dynamic DRF a fuller treatment.

The [4 December manuscript source](manuscript/draft-04.12.2026/) and the [superseded implementations, results, and supporting documents](obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/README.md) remain available as a record of the earlier study.

## Current benchmark

The revised comparison runs double-heap DRF and DPDRF at 0%, 2%, 4%, and 7.5% reserve on 18 matched workloads. Double-heap DRF achieved the highest mean utilisation at all three capacity multipliers. Its scheduler time rose from 9.49 to 35.99 ms as capacity quadrupled, while DPDRF scheduler time stayed comparatively stable at each reserve setting, which is consistent with the static capacity-scaling findings of the PDRF paper ([PDRF repository](https://github.com/serdarmetin/Precomputed-Dominant-Resource-Fairness)). DPDRF used fewer scheduler-induced task stops at each multiplier. All five settings served every completed newcomer.

The [benchmark directory](experiments/runs/double-heap-benchmark/README.md) contains all 90 raw trial outputs, per-case summaries, the service-continuity analysis, and instructions to reproduce the runs.

## Repository contents

| Directory | Contents |
| --- | --- |
| [`manuscript/working-draft/`](manuscript/working-draft/README.md) | Revised LaTeX manuscript. |
| [`implementations/`](implementations/README.md) | Double-heap DRF, DPDRF, the shared C timing controller, and analysis tools. |
| [`experiments/`](experiments/README.md) | Benchmark index and earlier pilot studies. |
| [`docs/`](docs/README.md) | Development notes and analyses. The [DPDRF model guide](DPDRF-model.md) documents the pre-transition model and benchmark. |
| [`obsoloted-trajectories/`](obsoloted-trajectories/README.md) | Superseded studies and preserved reproduction materials. |

## Build the working manuscript

From the repository root, with LaTeX, BibTeX, `latexmk`, `elsarticle`, and `adjustbox` installed, run:

```sh
cd manuscript/working-draft
latexmk -pdf main.tex
```
