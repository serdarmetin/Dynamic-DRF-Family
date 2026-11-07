#!/usr/bin/env python3
import csv
import os
import pathlib
import subprocess
import sys

DATA = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/cpu_memory_demands_2.csv")
BINARY = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "./drf_pdrf_compare")
OUT = pathlib.Path("results")
OUT.mkdir(exist_ok=True)

def read_totals(path):
    totals = [0.0, 0.0]
    rows = zero_rows = 0
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["cpu", "memory"]:
            raise ValueError(f"Expected CSV header cpu,memory; got {reader.fieldnames}")
        for row in reader:
            cpu, memory = float(row["cpu"]), float(row["memory"])
            if not all(map(lambda x: x >= 0 and x < float("inf"), (cpu, memory))):
                raise ValueError(f"Invalid demand at input row {rows + 2}")
            rows += 1
            if cpu == 0 and memory == 0:
                zero_rows += 1
                continue
            totals[0] += cpu
            totals[1] += memory
    return rows, zero_rows, totals

rows, zero_rows, totals = read_totals(DATA)
scales = [float(x) for x in os.environ.get("CAPACITY_SCALES", "0.25,0.5,1.0").split(",")]
if not scales or any(x <= 0 or x > 1 for x in scales):
    raise ValueError("CAPACITY_SCALES must contain values in (0, 1].")

summary = OUT / "benchmark_summary.csv"
with summary.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["scale", "capacity_cpu", "capacity_memory", "tasks", "DRF_ms", "PDRF_ms", "different_task_allocations"])
    for scale in scales:
        capacity = [totals[0] * scale, totals[1] * scale]
        run_dir = OUT / f"scale_{scale:g}"
        run_dir.mkdir(exist_ok=True)
        result = subprocess.run(
            [str(BINARY.resolve()), str(DATA.resolve()), str(capacity[0]), str(capacity[1])],
            cwd=run_dir, check=True, text=True, capture_output=True
        )
        (run_dir / "stdout.txt").write_text(result.stdout)
        (run_dir / "stderr.txt").write_text(result.stderr)
        metrics = {}
        for line in result.stdout.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                metrics[key] = value
        writer.writerow([scale, *capacity, metrics["tasks"], metrics["DRF_ms"], metrics["PDRF_ms"], metrics["different_task_allocations"]])
        print(f"scale={scale:g}: {result.stdout.strip().replace(chr(10), '; ')}")

(OUT / "input_audit.txt").write_text(
    f"input_rows={rows}\nall_zero_rows_excluded={zero_rows}\npositive_demand_rows={rows-zero_rows}\n"
    f"sum_cpu={totals[0]:.17g}\nsum_memory={totals[1]:.17g}\n"
)
