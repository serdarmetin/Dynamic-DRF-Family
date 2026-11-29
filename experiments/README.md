# Experiments

This directory is reserved for the study's redesigned comparative experiments. No corrected native-C comparison results have been produced yet; timing calibration and the experimental protocol remain pending under the [roadmap](../ROADMAP.md).

- [Parameter-development pilots](../pilots/README.md) document how capacity, reserve and trigger choices developed.
- [Backtracked experimental trajectories](../obsoloted-trajectories/README.md) retain superseded comparisons, including all result sets formerly grouped under `incremental-drf-pilot`.
- [C implementation](../implementations/c/README.md) contains the current schedulers and event engine.
- [Python reference and shared utilities](../implementations/python/README.md) support correctness checks and saved-data handling.

The older `low-buffer-recomputation-pilot`, `failure-time-extension` and `matched-pdrf-pilot` directories remain here for now. They contain earlier model-development work and helper code still used by the reference and historical runners. They are not new corrected comparison results.

Experiments, workload replays and timing measurements require explicit confirmation. Reading, reorganising or documenting saved files does not authorise rerunning them.
