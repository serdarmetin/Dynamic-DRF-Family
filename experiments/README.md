# Experiments

The DPDRF manuscript compares non-resetting DRF, resetting DRF, and DPDRF with 0% and 7.5% reserve on matched workloads. The benchmarks use the [native C schedulers and controller](../implementations/emulated%20timing/c/README.md) and incorporate measured scheduler runtimes into the workload replay.

## Results and reproduction

- [Main benchmark results](runs/revised-execution-results/) contain workload definitions, raw scheduler outputs, and per-trial summaries.
- [Matched local-machine runs](runs/full-timing-laptop-1s/) support the comparison of scheduler timings across environments.
- [Arrival-rate seniority experiments](runs/arrival-rate-seniority/README.md) document the rate-switch experiment and matched steady-rate control.
- [Replay instructions](runs/FULL-TIMING.md) explain how to build the schedulers and rerun the workload matrix on Linux. See the [experiment run index](runs/README.md) for the timing pilot.

## Earlier experiments

The [parameter-development pilots](../pilots/README.md) document earlier capacity, reserve, and trigger choices. The [historical archive](../obsoloted-trajectories/README.md) preserves superseded comparisons. 
The [failure-time extension](failure-time-extension/) continued one early low-buffer DPDRF run to see when a full recomputation would first fail to give every active user at least one task. The run reached its 150-second wall-clock limit without a failure. Earlier runners also use its allocation engine.
