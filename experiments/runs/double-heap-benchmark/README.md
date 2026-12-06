# Double-heap DRF and DPDRF benchmark

The working manuscript compares double-heap DRF and DPDRF at reserves of 0%, 2%, 4%, and 7.5%. Each setting was replayed on the same 18 one-second workloads, rotating the policy order across cases. The saved workload definitions are in the [earlier benchmark archive](../../../obsoloted-trajectories/2026-12-06-drf-rdrf-benchmark/experiments/runs/revised-execution-results/run/main/).

- [Per-case results](results.json) contains the 90 workload-policy summaries.
- [Raw runs](runs/) contains one compressed JSONL output per workload and policy.
- [Run manifest](manifest.json) records the replay environment and source and workload hashes. It retains the original source checkout metadata.
- [Continuity results](continuity-results.json) comes from a separate replay with a per-user scheduler-stop counter. The instrumentation patch is provided in [user-stops.patch](user-stops.patch).

## Replay

From the repository root on Linux, build both schedulers and replay into a new output directory.

```sh
make -C 'implementations/emulated timing/c'
python3 experiments/runs/double-heap-benchmark/replay.py --output ./double-heap-replay
```

For the continuity check, instrument and build a temporary copy of the same sources.

```sh
build=$(mktemp -d)
cp 'implementations/emulated timing/c/'*.c 'implementations/emulated timing/c/'*.h "$build/"
patch -d "$build" -p1 < experiments/runs/double-heap-benchmark/user-stops.patch
cc -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror "$build/controller.c" "$build/scheduler_dpdrf.c" -lm -o "$build/dpdrf"
cc -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror "$build/controller.c" "$build/scheduler_balanced_drf.c" -lm -o "$build/balanced_drf"
python3 experiments/runs/double-heap-benchmark/replay_continuity.py --build "$build" --output ./double-heap-continuity-replay
```
