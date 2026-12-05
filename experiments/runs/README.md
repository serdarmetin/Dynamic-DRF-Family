# Experiment runs

| Description | File or directory |
| --- | --- |
| Main benchmark results | [`revised-execution-results/`](revised-execution-results/) |
| Benchmark replay instructions | [`FULL-TIMING.md`](FULL-TIMING.md) |
| Benchmark runner | [`full_timing.py`](full_timing.py) |
| Matched local-machine results | [`full-timing-laptop-1s/`](full-timing-laptop-1s/) |
| Arrival-rate seniority runs | [`arrival-rate-seniority/`](arrival-rate-seniority/README.md) |
| Saved timing pilot results | [`revised-pilot/`](revised-pilot/) |
| Saved main and session-duration sweep results | [`revised-sweep/`](revised-sweep/) |
| Timing pilot runner | [`timing_pilot.py`](timing_pilot.py) |

## Timing pilot

Run the matched emulated timing pilot from the repository root:

```sh
python3 experiments/runs/timing_pilot.py
```

The pilot builds the schedulers and replays one fixed trace three times across NRDRF, RDRF, and DPDRF with 0% and 7.5% reserve. It pins the runner and its child processes to one logical CPU. The 60-second limit applies to the three repetitions together, after compilation. Leave the machine idle during the run.

Each invocation creates a new directory under `timing-pilot/`. Its `summary.json` records the source commit, settings, elapsed time per repetition, workload trace hash, and scheduler summaries. Each repetition keeps its workload, manifest, raw JSONL outputs, and runner log. If a run times out, the directory retains the results collected so far.

Commit and push the new run directory to archive the results alongside the experiment script.

Each user record includes the observed wait and its three components in workload units. Scheduler busy time ends when arrival processing begins. Resource wait is charged only to NRDRF, from a failed fit until reconsideration, departure or the horizon. The remaining wait is scheduling time. Observation ends at the first allocation, or at departure or the horizon for an unserved user. The pilot verifies the breakdown against these endpoints and records how many user records it checked.

The two older timing pilots used the earlier demand generator, which excluded equal coordinates. Their results are in the [historical archive](../../obsoloted-trajectories/timing-pilot/).
