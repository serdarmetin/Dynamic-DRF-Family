# Backtracked experimental trajectories

This folder keeps historical experimental paths that have been superseded or set aside. It preserves their reports, data, plots and associated scripts so that earlier decisions can be revisited. These results are not part of the current study's experimental evidence.

- [6 December DRF/rDRF benchmark archive](2026-12-06-drf-rdrf-benchmark/README.md). Preserves the implementation and results that preceded the double-heap DRF comparison.
- [Incremental-DRF development](incremental-drf/README.md): earlier plain/extended comparisons, Python timing pilots and comparative sweeps. Their experiment settings predate the corrected C evaluation; original files and result-folder structures are retained.
- [Duration-heterogeneity results](duration-heterogeneity-results/README.md): retired temporal experiment design, including the one-second/one-minute mappings and earlier DRF comparator. Rescaling arrivals and sessions together did not isolate the intended session-duration effect.

Shared Python reference code and archive assembly are under [archived Python implementation](2026-12-06-drf-rdrf-benchmark/implementations/simulated%20timing/python/README.md). Parameter-development studies and their dedicated scripts are under [`pilots/`](../experiments/pilots/README.md).

The old sweep workflow is retained inside `incremental-drf/workflows/`, outside GitHub's active workflow directory. It is a historical file, not active automation. The publication helper `finalize_unreserved_sweep.py` is also a historical record and must not be used to update the current manuscript or repository narrative.

Numerical data, plots, raw archive parts and saved metadata are preserved. Historical metadata and source hashes may name the original locations; they document the original runs. No experiments were rerun during reorganisation.

- [Emulated timing pilots](timing-pilot/): two runs using the earlier demand generator, which excluded equal coordinates.
