# Timing pilot

The [saved pilot workloads](revised-pilot/pilot/) contain one workload file per repetition. A new run writes its measured timings and logs to `runs/`.

Run the matched emulated timing pilot from the repository root:

```sh
python3 experiments/pilots/timing-pilot/timing_pilot.py
```

The pilot builds the schedulers and replays one fixed trace three times under non-resetting DRF (`nrdrf`), resetting DRF (`rdrf`), and DPDRF with 0% and 7.5% reserve. It pins the runner and its child processes to one logical CPU. The 60-second limit applies to the three repetitions together, after compilation. Leave the machine idle during the run.

Each invocation creates a new directory under `runs/` in this pilot directory. Its `summary.json` records the source commit, settings, elapsed time per repetition, workload trace hash, and scheduler summaries. Each repetition keeps its workload, manifest, raw JSONL outputs, and runner log. If a run times out, the directory retains the results collected so far.

Each user record includes the observed wait and its three components in workload units. Scheduler busy time ends when arrival processing begins. Resource wait is charged only to non-resetting DRF, from a failed fit until reconsideration, departure or the horizon. The remaining wait is scheduling time. Observation ends at the first allocation, or at departure or the horizon for an unserved user. The pilot verifies the breakdown against these endpoints and records how many user records it checked.

The two older timing pilots used the earlier demand generator, which excluded equal coordinates. Their results are in the [historical archive](../../../obsoloted-trajectories/timing-pilot/).
