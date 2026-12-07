# Dynamic schedulers with measured scheduler time

The C executables share a timing controller and accept the same JSON workload format.

| Executable | Scheduler |
| --- | --- |
| `target_drf` | Catch-up DDRF takes its target from the forward-heap head, inheriting an outstanding target or using the head's current allocated dominant share. It ranks donors by their current share and searches for another candidate if the heap head cannot donate. |
| `reverse_drf` | Reverse-order DRF ranks donors by their share after removing one task. Its settled allocation matches fresh non-skipping DRF under the same tie-breakers and fixed active set. |
| `dpdrf` | DPDRF accepts a configurable reserve. |
| `balanced_drf` | Original double-heap DRF with a one-task tolerance and a first-service override. This target reproduces the earlier benchmark. |

Both current DRF variants favour larger per-task dominant shares on assignment ties and smaller per-task dominant shares on reclamation ties. They apply one task start or stop at a time.

From this directory on Linux, build the schedulers and run the example workload.

```sh
make
python3 run_c.py example-workload.json --binary ./target_drf
python3 run_c.py example-workload.json --binary ./reverse_drf
python3 run_c.py example-workload.json
```

The controller emits JSONL records with resource use, scheduler timings, and per-user service. See the [current comparison](../../../experiments/runs/dynamic-drf-comparison/README.md) and the [original benchmark](../../../experiments/runs/double-heap-benchmark/README.md) for replay instructions.
