# Revised DPDRF experiments in the execution environment

The benchmark sources were retrieved from upstream commit `f6d8dae7421cb08b6670c771da3f3ab67b2eb2db` and checked against their Git blob IDs. The runner manifest identifies the corresponding local source-only commit. It also records SHA-256 hashes for the scheduler and workload generation sources. All 55 regenerated workload files were checked against the corresponding blobs on GitHub.

The runs used one logical CPU (CPU 0), AMD EPYC 9V74, Linux 6.18.64 x86-64, GCC 14.2.0 and Python 3.12.14. The pilot consists of three replays of one workload. The main and duration experiments use two workload blocks per design cell.

The trial results retain scheduler summaries and per-trial aggregates for completed initial users and newcomers. Duration studies additionally report newcomer aggregates by session type for arrivals at or after workload time 10. The raw archive includes the original per-user JSONL records, the manifest, workload files, logs and the aggregation scripts.
