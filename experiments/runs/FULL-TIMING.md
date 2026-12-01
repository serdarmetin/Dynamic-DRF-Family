# Full emulated timing run

From the repository root on Linux:

```sh
python3 experiments/runs/full_timing.py --output experiments/runs/full-timing-laptop
```

The runner builds the schedulers and pins itself and its child processes to one
logical CPU. It runs 144 main trials and 64 session-duration trials. Use
`--study main` or `--study duration` to run either study separately. To resume,
rerun the command with the same output directory and source checkout. Finished
configurations are skipped. Use one runner per output directory.

Every case saves the matched workload and capacities, compressed raw JSONL,
and one compact summary per policy and reserve setting. Session-duration cases
also save type labels indexed by user ID. Their primary user cohort consists
of users arriving at or after workload time 10 and completing observation
before time 50. The scheduler summary records utilisation and busy percentage
after time 10 separately. Whole-run operation counts and timings remain
available in the same summary.

Each scheduler process measures 200,000 empty intervals at startup after 1,000
warm-up intervals. It uses the mean after trimming 1% from each tail as its
clock baseline. It subtracts this baseline from each live duration with a floor
of zero before advancing workload time. The summary retains the baseline,
raw and corrected operation totals, and the count of zeroed intervals. The output manifest records the source revision, source
hashes, and runtime metadata. The runner checks per-user wait components before
marking each configuration finished.
