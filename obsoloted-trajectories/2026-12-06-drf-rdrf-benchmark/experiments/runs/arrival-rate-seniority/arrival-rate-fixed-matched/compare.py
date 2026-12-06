import gzip
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent
old = root.parent / "arrival-rate-switch"

def read(case, policy):
    trace_path = case / f"{policy}.jsonl.gz"
    if policy == "drf" and not trace_path.exists():
        trace_path = case / "nrdrf.jsonl.gz"
    with gzip.open(trace_path, "rt") as f:
        rows = [json.loads(line) for line in f]
    return ({r["time"]:dict(r["counts"]) for r in rows if r["type"]=="checkpoint"},
            {r["user_id"]:r for r in rows if r["type"]=="user"})

for rep in range(2):
    case = root / f"r{rep}"
    workload = json.loads((case / "workload.json").read_text())
    mapping = {int(k):v for k,v in workload["matched_all_ids"].items()}
    post = {int(k):v for k,v in workload["matched_post_ids"].items()}
    for policy in ("drf", "rdrf"):
        a, ua = read(old / case.name, policy)
        b, ub = read(case, policy)
        pairs = [(i,mapping[i]) for i,tasks in a[10].items()
                 if tasks and b[10].get(mapping[i],0) and i in a[11] and mapping[i] in b[11]]
        newcomers = [(i,j) for i,j in post.items() if i in a[11] and j in b[11]]
        ratios = []
        for k,(states,users) in enumerate(((a,ua),(b,ub))):
            def share(group):
                return mean(states[11][pair[k]]*users[pair[k]]["ds"] for pair in group)
            ratios.append(share(pairs)/share(newcomers))
        print(case.name,policy,len(pairs),len(newcomers),*ratios)
