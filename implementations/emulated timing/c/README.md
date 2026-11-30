# Emulated timing implementation

This directory contains three standalone C schedulers and the Python controller for wall-clock emulation:

- `nrdrf`: non-resetting heap-based DRF;
- `rdrf`: release-all resetting DRF;
- `dpdrf`: DPDRF, run with 0% and 7.5% reserve.

The controller and scheduler are separate threads pinned to distinct physical CPU cores. The controller uses an absolute monotonic deadline across consecutive scheduler operations. It signals an event deadline without polling. The scheduler completes its current atomic operation and waits at a safe boundary. The controller thread applies the event to the user pool, then wakes the scheduler. Any policy response runs on the scheduler thread.

When the scheduler has no work before the next event, the timer is disarmed and workload time advances directly to that event. Idle wall-clock time is therefore not introduced into the experiment.

## Atomic operations and measurements

The engine records monotonic wall-clock duration and count for:

- DPDRF target calculation;
- one DRF heap selection, feasibility check, and possible task assignment;
- DRF reset preparation;
- DPDRF arrival or departure decisions;
- DRF arrival and blocked-user decisions;
- one DPDRF per-user allocation change.

DPDRF target calculation is atomic. Its allocation changes are applied user by user. Arrivals during target calculation enter the pool and cause a following recomputation. During allocation, committed but not yet applied assignments are included in feasibility checks.

NRDRF retains users whose next task does not fit and reconsiders them after resources are released. RDRF and DPDRF handle an event after the current atomic operation. Allocations take effect at operation completion within the observation window. Departures release resources and end service at the boundary where they are handled. The output reports event-to-boundary delay in workload units and operation time in seconds.

## Build and run

The Linux implementation requires two available physical CPU cores, a C11 compiler, POSIX threads, Make, and Python 3.

```sh
cd "implementations/emulated timing/c"
make
python3 run_c.py example-workload.json
```

To generate a matched workload and run NRDRF, RDRF, and the two DPDRF reserve settings:

```sh
python3 run_experiment.py --seconds-per-unit 1
python3 analyse_results.py ../../../experiments/emulated-timing/results
```

The four scheduler executions are serial. Every execution uses the same scheduler core, controller core, and workload trace.

## Input and output

Each executable reads fixed-order whitespace-delimited input produced by `run_c.py`: two integer capacities, the rational reserve, horizon and physical seconds per workload unit, initial-user and event counts, initial demands, and ordered event rows.

The ordinary output is JSONL. It contains full-computation records, one summary, and per-user service records. The summary includes utilisation, task changes, event delay, core assignments, scheduler busy percentage, and counts and elapsed seconds for every scheduler-operation category. `--states` adds state snapshots.

The parser assumes structured input. Capacity and demand quantities use native unsigned integers. DPDRF share calculations use `long double`; workload time and service integrals use `double`.

The simulated timing implementation and its calibration-driven interface remain under `../../simulated timing/`.
