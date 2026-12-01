# Revised DPDRF experiments in the execution environment

The benchmark sources were retrieved from upstream commit `f6d8dae7421cb08b6670c771da3f3ab67b2eb2db` and checked against their Git blob IDs. The runner manifest identifies the corresponding local source-only commit. It also records SHA-256 hashes for the scheduler and workload generation sources. All 55 regenerated workload files were checked against the corresponding blobs on GitHub.

The runs used one logical CPU (CPU 0), AMD EPYC 9V74, Linux 6.18.64 x86-64, GCC 14.2.0 and Python 3.12.14. The pilot consists of three replays of one workload. The main and duration experiments use two workload blocks per design cell.

The trial results retain scheduler summaries and per-trial aggregates for completed initial users and newcomers. Duration studies additionally report newcomer aggregates by session type for arrivals at or after workload time 10. The [raw run directories](run/) contain 55 workload files and the original per-user JSONL outputs and summaries for all 220 trials (12 pilot, 144 main, and 64 duration trials). The [run manifest](run/manifest.json) records the sources and environment. The main and duration archives contain both workload-time mappings; the manuscript’s main comparison uses the one-second runs.
