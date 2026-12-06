# Dynamic DRF and DPDRF comparison

The replay runs target-based DRF, reverse-order DRF, and DPDRF with reserves of 0%, 2%, 4%, and 7.5% on 18 matched one-second workloads. Each capacity multiplier has six traces. The main comparison uses both DRF variants and DPDRF at 0% and 2%. The sensitivity comparison uses all four reserve settings.

From a full checkout on Linux, build and replay.

```sh
make -C 'implementations/emulated timing/c'
python3 experiments/runs/dynamic-drf-comparison/replay.py --output ./dynamic-drf-replay
```

The replay defaults to the tracked workload definitions in the [benchmark archive](../../../obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/experiments/runs/revised-execution-results/run/main/). With a sparse checkout, include that directory or pass `--workloads` with the directory containing the same 18 case folders. The output directory must be new. It receives 108 compressed run outputs, their per-case summaries, and a manifest with environment, source, and workload hashes.

The earlier comparison uses the [matched results](results.json) with their [manifest](manifest.json). The 1× reserve check is recorded in the [rerun results](reserve-c1-rerun.json) and [rerun manifest](reserve-c1-rerun-manifest.json).

The current manuscript uses the [20-block demand spread replication](../spread-replication/README.md).
