# Experiments

This directory is reserved for the study's redesigned comparative experiments. No corrected native-C comparison results have been produced yet; timing calibration and the experimental protocol remain pending under the [roadmap](../ROADMAP.md).

- [Parameter-development pilots](../pilots/README.md) document how capacity, reserve and trigger choices developed.
- [Backtracked experimental trajectories](../obsoloted-trajectories/README.md) retain superseded comparisons, including all result sets formerly grouped under `incremental-drf-pilot`.
- [C implementation](../implementations/simulated%20timing/c/README.md) contains the current schedulers and event engine.
- [Python reference and shared utilities](../implementations/simulated%20timing/python/README.md) support correctness checks and saved-data handling.

The earlier `failure-time-extension` directory remains here for now. Its allocation engine is still used by the reference and historical runners. The low-buffer recomputation and matched-PDRF studies are now under `pilots/`. None of these earlier studies is a new corrected C comparison result.

Experiments, workload replays and timing measurements require explicit confirmation. Reading, reorganising or documenting saved files does not authorise rerunning them.
