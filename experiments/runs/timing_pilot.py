#!/usr/bin/env python3
"""Replay a fixed scheduler workload three times and archive the results."""
import json
import math
import os
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "implementations/emulated timing/c"
ARCHIVE = Path(__file__).resolve().parent / "timing-pilot"
PARAMETERS = ["--runs", "1", "--horizon", "10", "--seed", "20261123"]
REPEATS = 3
LIMIT = 60


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    subprocess.run(["make", "-B"], cwd=BUILD, check=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    output = Path(mkdtemp(prefix=f"{stamp}-", dir=ARCHIVE))
    print(f"Results: {output.relative_to(ROOT)}", flush=True)

    cpu = min(os.sched_getaffinity(0))
    report = {
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "logical_cpu": cpu,
        "runner_args": PARAMETERS,
        "repetitions_requested": REPEATS,
        "timeout_seconds": LIMIT,
        "repetitions": [],
    }
    save(output / "summary.json", report)
    deadline = time.monotonic() + LIMIT
    expected_hash = None

    for repeat in range(1, REPEATS + 1):
        run_dir = output / f"repeat-{repeat:02d}"
        run_dir.mkdir()
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        command = [
            "timeout", "--kill-after=1s", f"{remaining:.6f}s",
            "taskset", "-c", str(cpu), "python3", str(BUILD / "run_experiment.py"),
            *PARAMETERS, "--output", str(run_dir),
        ]
        with (run_dir / "runner.log").open("w") as log:
            start = time.monotonic()
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            elapsed = time.monotonic() - start
        entry = {"repeat": repeat, "wall_seconds": elapsed, "exit_code": result.returncode}
        report["repetitions"].append(entry)
        save(output / "summary.json", report)
        if result.returncode:
            raise SystemExit(f"Repeat {repeat} exited with {result.returncode}. See {run_dir / 'runner.log'}")

        manifest = json.loads((run_dir / "manifest.json").read_text())
        run_data, = manifest["runs"]
        trace_hash = run_data["trace_sha256"]
        if expected_hash is None:
            expected_hash = trace_hash
        if trace_hash != expected_hash:
            raise SystemExit(f"Repeat {repeat} generated a different workload trace")
        entry["trace_sha256"] = trace_hash
        entry["configurations"] = []
        for configuration in run_data["outputs"]:
            with (run_dir / run_data["directory"] / configuration["file"]).open() as stream:
                summary = None
                users_checked = 0
                for line in stream:
                    row = json.loads(line)
                    if row["type"] == "summary":
                        summary = row
                    if row["type"] != "user":
                        continue
                    parts = [row[key] for key in (
                        "wait_scheduler_busy", "wait_scheduling", "wait_resources",
                    )]
                    endpoint = row["waiting_to_first"]
                    if endpoint is None:
                        endpoint = row["end"] - row["arrival"]
                    if (any(part < 0 for part in parts)
                            or not math.isclose(sum(parts), endpoint, abs_tol=1e-10)
                            or not math.isclose(row["wait_observed"], endpoint, abs_tol=1e-10)
                            or (configuration["policy"] != "nrdrf" and parts[2] != 0)):
                        raise ValueError(f"Invalid wait breakdown in {configuration['file']} for user {row['user_id']}")
                    users_checked += 1
                if summary is None:
                    raise ValueError(f"Missing scheduler summary in {configuration['file']}")
            seconds = sum(op["seconds"] for op in summary["operation_timing"].values())
            entry["configurations"].append({
                **configuration, "scheduler_seconds": seconds, "summary": summary,
                "wait_breakdowns_checked": users_checked,
            })
        save(output / "summary.json", report)

    report["completed"] = len(report["repetitions"]) == REPEATS
    save(output / "summary.json", report)
    if not report["completed"]:
        raise SystemExit("Pilot reached its time limit. Partial results were retained.")


if __name__ == "__main__":
    main()
