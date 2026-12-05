import gzip
import json
import os
import random
import sys
from pathlib import Path

output = Path(__file__).resolve().parent
previous = output.parent / "arrival-rate-switch"
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "experiments/runs"))
from full_timing import load_module, run, verify, write_json

cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
engine = load_module(root / "experiments/pilots/failure-time-extension/run_dynamic.py", "fixed_engine")
static = load_module(root / "experiments/pilots/capacity-buffer/run_pilot.py", "fixed_static")
manifest = json.loads((previous / "manifest.json").read_text())
manifest.update(rates=[300,300], cpu=cpu, comparison_time=10,
                matching="Original pre-switch arrivals are moved in order onto a random subset of the 300/s arrival times. Their demands and lifetimes are preserved. Post-switch events match exactly.")
write_json(output / "manifest.json", manifest)
for rep in range(2):
    case = output / f"r{rep}"
    case.mkdir(exist_ok=True)
    original = json.loads((previous / case.name / "workload.json").read_text())
    seed = original["seed"]
    initial = original["initial_demands"] + static.generate(200, seed + 103, 10000, .5, .15)
    rng = random.Random(seed + 100)
    lifetimes = random.Random(seed + 101)
    draw = engine.sampler(manifest["demand"], random.Random(seed + 102))
    trace = [tuple(e) for e in original["trace"] if e[2] < 100]
    trace.extend((end, "departure", i, d) for i,d in enumerate(initial[100:], 100)
                 if (end := lifetimes.expovariate(1)) < 20)
    early = [e for e in original["trace"] if e[1]=="arrival" and e[0]<10]
    departures = {e[2]:e[0] for e in original["trace"] if e[1]=="departure"}
    extras = 0
    extra_time = rng.expovariate(200)
    while extra_time < 10:
        extras += 1
        extra_time += rng.expovariate(200)
    size = len(early) + extras
    times = sorted(10 * rng.random() for _ in range(size))
    preserved_slots = set(rng.sample(range(size), len(early)))
    early_iter = iter(early)
    id_map = {i:i for i in range(100)}
    for slot, arrival in enumerate(times):
        i = len(initial) + slot
        if slot in preserved_slots:
            old_time, _, old_id, demand = next(early_iter)
            id_map[old_id] = i
            assert old_id in departures
            end = arrival + (departures[old_id]-old_time)
        else:
            demand = draw()
            end = arrival + lifetimes.expovariate(1)
        trace.append((arrival, "arrival", i, demand))
        if end < 20:
            trace.append((end, "departure", i, demand))
    i = len(initial) + size
    post_ids = {e[2]: i+j for j,e in enumerate(
        e for e in original["trace"] if e[1]=="arrival" and e[0]>=10)}
    id_map.update(post_ids)
    trace.extend((t,kind,post_ids[user],d) for t,kind,user,d in original["trace"] if user in post_ids)
    trace.sort()
    write_json(case / "workload.json", dict(seed=seed, capacities=original["capacities"],
        initial_demands=initial, trace=trace, matched_post_ids=post_ids, matched_all_ids=id_map))
    for policy in (("nrdrf","rdrf") if rep==0 else ("rdrf","nrdrf")):
        rows = run(previous / "build", policy, original["capacities"], initial, trace, None, 1, 20, 0)
        summary, n = verify(rows, policy)
        assert not summary["failed"] and summary["initial_completed"] and n==i+len(post_ids)
        assert sum(r["type"]=="checkpoint" for r in rows)==7
        with gzip.open(case / f"{policy}.jsonl.gz","wt") as dest:
            for row in rows:
                dest.write(json.dumps(row,separators=(",",":"),allow_nan=False)+"\n")
        print(rep,policy,n,flush=True)
