# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. Fitting arrivals retain incumbent allocations; departures release capacity. Full PDRF is recomputed when an arrival cannot be served at the current target. The aim is fewer recomputations and task changes at an acceptable allocated-utilization cost.

## Start here

- [Model, analysis, and research roadmap](DPDRF-model.md): the original arrival-triggered mechanism, analysis up to first service-guarantee failure, evaluation design, and remaining work.
- [Experiment overview](experiments/README.md): the consolidated numerical checkpoint, policy comparisons, retained data, and validation commands.

The original policy has an analytical characterization. A departure-triggered variant has also been tested: it recomputes after a relative utilization drop greater than 10% on both resources. Its analytical extension and broader numerical evaluation remain open. The pilots use declared integer task demands and report allocated capacity, rather than measured hardware consumption.

Hierarchical partitioning is a separate study in [HPDRF](https://github.com/serdarmetin/Hierarchical-Precomputed-Dominant-Resource-Fairness).

## Reproduction

The numerical core uses Python's standard library; Python 3.12.14 was used for the recorded runs. Optional figure generation uses the versions in [requirements-plots.txt](requirements-plots.txt). Each experiment report specifies its inputs, seeds, commands, and output hashes. Run validation commands from the [experiment overview](experiments/README.md) before launching simulations.

Use a separate output directory for reruns to preserve the recorded checkpoint. Wall-clock-limited runs may end at different event counts on different machines; event-count reproduction is documented where supported.
