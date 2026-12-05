# Experiments

The DPDRF manuscript compares non-resetting DRF, resetting DRF, and DPDRF with 0% and 7.5% reserve on matched workloads. The benchmarks use the [native C schedulers and controller](../implementations/emulated%20timing/c/README.md) and incorporate measured scheduler runtimes into the workload replay.

## Directory outline

- [`runs/`](runs/README.md) contains the main benchmark results, the matched local-machine runs, the arrival-rate seniority experiments, and instructions for replaying the benchmarks. Its README maps each item to its filename or directory.
- [`pilots/`](pilots/README.md) contains the exploratory studies, including the [failure-time extension](pilots/failure-time-extension/README.md). That pilot extended one low-buffer DPDRF run to see when full recomputation would first fail to give every active user at least one task. The run reached its 150-second wall-clock limit without a failure.

The [historical archive](../obsoloted-trajectories/README.md) preserves superseded comparisons.
