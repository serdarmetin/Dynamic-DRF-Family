# Experiments

The DPDRF manuscript compares non-resetting DRF, resetting DRF, and DPDRF with 0% and 7.5% reserve on matched workloads. The benchmarks use the [native C schedulers and controller](../implementations/emulated%20timing/c/README.md) and incorporate measured scheduler runtimes into the workload replay.

## Directory outline

- [`runs/`](runs/README.md) contains the main benchmark results, the matched local-machine runs, the arrival-rate seniority experiments, and instructions for replaying the benchmarks. Its README maps each item to its filename or directory.
- [`failure-time-extension/`](failure-time-extension/) continued one early low-buffer DPDRF run to see when a full recomputation would first fail to give every active user at least one task. The run reached its 150-second wall-clock limit without a failure. Earlier runners also use its allocation engine.

The [parameter-development pilots](../pilots/README.md) document earlier capacity, reserve, and trigger choices. The [historical archive](../obsoloted-trajectories/README.md) preserves superseded comparisons.
