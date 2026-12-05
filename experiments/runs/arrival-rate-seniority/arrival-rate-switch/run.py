import gzip
import json
import os
import platform
import random
import sys
from pathlib import Path

output = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "experiments/runs"))
from full_timing import load_module, run, verify, write_json

cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
engine = load_module(root / "experiments/pilots/failure-time-extension/run_dynamic.py", "switch_engine")
static = load_module(root / "experiments/pilots/capacity-buffer/run_pilot.py", "switch_static")
switch, horizon = 10, 20
params = dict(reference_grid=10000, mu=.5, sigma=.15)
write_json(output / "manifest.json", dict(cpu=cpu, processor=platform.processor(),
    cpuinfo=next(line.strip() for line in open('/proc/cpuinfo') if line.startswith('model name')),
    platform=platform.platform(), source="7cdf99190cd7d9ae1bc76b5426c45919b3c5df48",
    mean_session=1, switch=switch, horizon=horizon, rates=[100,300],
    capacity_rule="1.5 times balanced base of 200 users", demand=params,
    checkpoint_times=[8,10,10.25,10.5,11,12,13]))
for rep in range(2):
    seed = 2026120300 + 4 * rep
    arrival_rng, lifetime_rng = random.Random(seed), random.Random(seed + 1)
    draw = engine.sampler(params, random.Random(seed + 2))
    reference = static.generate(200, seed + 3, 10000, .5, .15)
    base, *_ = static.balance(reference, seed + 1000)
    caps = [round(1.5 * value) for value in base]
    initial = reference[:100]
    trace = [(end, "departure", i, d) for i, d in enumerate(initial)
             if (end := lifetime_rng.expovariate(1)) < horizon]
    i = len(initial)
    for start, stop, rate in [(0,switch,100),(switch,horizon,300)]:
        arrival = start + arrival_rng.expovariate(rate)
        while arrival < stop:
            demand = draw()
            end = arrival + lifetime_rng.expovariate(1)
            trace.append((arrival, "arrival", i, demand))
            if end < horizon:
                trace.append((end, "departure", i, demand))
            arrival += arrival_rng.expovariate(rate)
            i += 1
    trace.sort()
    case = output / f"r{rep}"
    case.mkdir(exist_ok=True)
    write_json(case / "workload.json", dict(seed=seed, capacities=caps,
        initial_demands=initial, trace=trace))
    for policy in (("nrdrf","rdrf") if rep == 0 else ("rdrf","nrdrf")):
        rows = run(output / "build", policy, caps, initial, trace, None, 1, horizon, 0)
        summary, n = verify(rows, policy)
        assert not summary["failed"] and summary["initial_completed"] and n == i
        assert sum(r["type"]=="checkpoint" for r in rows) == 7
        with gzip.open(case / f"{policy}.jsonl.gz", "wt") as dest:
            for row in rows:
                dest.write(json.dumps(row, separators=(",",":"), allow_nan=False) + "\n")
        print(rep, policy, n, summary["scheduler_busy_percent"], flush=True)
