# Implementations

The manuscript benchmarks use the [emulated-timing C implementation](emulated%20timing/c/README.md). Start with the [benchmark replay instructions](../experiments/runs/FULL-TIMING.md) to build the schedulers and reproduce the workload runs.

| Directory | Contents |
| --- | --- |
| [`emulated timing/`](emulated%20timing/) | Live scheduler timings. The [C implementation](emulated%20timing/c/README.md) contains the controller and sources for three scheduler executables, `drf` for non-resetting DRF, `rdrf` for resetting DRF, and `dpdrf`, the DPDRF implementation with configurable reserve capacity used for both variants in the study (0% and 7.5%). The [Python code](emulated%20timing/python/README.md) includes reference and validation tools. |
| [`simulated timing/`](simulated%20timing/) | Earlier timing implementation, with separate [C](simulated%20timing/c/README.md) and [Python](simulated%20timing/python/README.md) code. |
| [`analysis/`](analysis/) | Scripts to compare timing calibrations, check timing interpolation, and validate the departure-trigger equations. |
| [`code-documentation/`](code-documentation/README.md) | File descriptions and software design notes from earlier development. |

The [experiment index](../experiments/README.md) links to the saved benchmark outputs, workloads, and pilot studies.
