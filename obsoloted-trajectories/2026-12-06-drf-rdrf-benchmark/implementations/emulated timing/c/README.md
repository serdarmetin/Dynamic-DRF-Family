# Emulated timing implementation

This directory contains three standalone C schedulers and the Python controller for emulation with measured operation times:

- `drf`: non-resetting heap-based DRF;
- `rdrf`: release-all resetting DRF;
- `dpdrf`: DPDRF with configurable reserve capacity, used for both variants in the study (0% and 7.5%).

The controller and scheduler run on one thread. Each scheduler operation is measured with a monotonic clock. At completion, the controller advances workload time by the measured duration and handles due events before the scheduler continues. When the scheduler has no work, the controller advances directly to the next event.

## Atomic operations and measurements

The engine records monotonic wall-clock duration and count for:

- DPDRF target calculation;
- one DRF heap selection, feasibility check, and possible task assignment;
- DRF reset preparation;
- DPDRF arrival or departure decisions;
- DRF arrival and blocked-user decisions;
- one DPDRF per-user allocation change.

DPDRF target calculation is atomic. Its allocation changes are applied user by user. Arrivals during target calculation enter the pool and cause a following recomputation. During allocation, committed but not yet applied assignments are included in feasibility checks.

DRF retains users whose next task does not fit and reconsiders them after resources are released. RDRF and DPDRF handle an event after the current atomic operation. Allocations take effect at operation completion within the observation window. Departures release resources and end service at the boundary where they are handled. The output reports event-to-boundary delay in workload units and operation time in seconds.

## Build and run

The Linux implementation requires a C11 compiler, Make, and Python 3.

```sh
cd "implementations/emulated timing/c"
make
python3 run_c.py example-workload.json
```

To generate a matched workload and run DRF, RDRF, and the two DPDRF reserve settings:

```sh
python3 run_experiment.py --seconds-per-unit 1
python3 analyse_results.py ../../../experiments/emulated-timing/results
```

The four scheduler executions are serial. The four executions use the same workload trace.

## Input and output

Each executable reads fixed-order whitespace-delimited input produced by `run_c.py`: two integer capacities, the rational reserve, horizon and physical seconds per workload unit, initial-user and event counts, initial demands, and ordered event rows.

The ordinary output is JSONL. It contains full-computation records, one summary, and per-user service records. The summary includes utilisation, task changes, event delay, scheduler busy percentage, and counts and elapsed seconds for every scheduler-operation category. `--states` adds state snapshots.

The parser assumes structured input. Capacity and demand quantities use native unsigned integers. DPDRF share calculations use `long double`; workload time and service integrals use `double`.

The simulated timing implementation and its calibration-driven interface remain under `../../simulated timing/`.
