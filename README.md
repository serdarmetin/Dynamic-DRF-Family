# Dynamic Precomputed Dominant Resource Fairness

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. Fitting arrivals retain incumbent allocations; departures release capacity. Full PDRF is recomputed when an arrival cannot be served at the current target or a departure causes the configured relative utilization decrease. The aim is fewer recomputations and task changes at an acceptable allocated-utilization cost.

## Start here

- [Model, analysis, and research roadmap](DPDRF-model.md): the current two-trigger mechanism, analysis up to first service-guarantee failure, evaluation design, and remaining work.
- [Utilization in the literature and industry](docs/utilization-context.md): definitions, published reference points, and the limits of the current comparison.
- [Experiment overview](experiments/README.md): the consolidated numerical checkpoint, policy comparisons, retained data, and validation commands.

The analysis includes arrival-triggered and departure-triggered recomputation, with the departure threshold parameterized and currently set to a relative decrease greater than 10% on both resources. Preliminary simulations are available; broader numerical evaluation remains open. The pilots use declared integer task demands and report allocated capacity, rather than measured hardware consumption.

Hierarchical partitioning is a separate study in [HPDRF](https://github.com/serdarmetin/Hierarchical-Precomputed-Dominant-Resource-Fairness).

## Reproduction

The numerical core uses Python's standard library; Python 3.12.14 was used for the recorded runs. Optional figure generation uses the versions in [requirements-plots.txt](requirements-plots.txt). Each experiment report specifies its inputs, seeds, commands, and output hashes. Run validation commands from the [experiment overview](experiments/README.md) before launching simulations.

Use a separate output directory for reruns to preserve the recorded checkpoint. Wall-clock-limited runs may end at different event counts on different machines; event-count reproduction is documented where supported.
