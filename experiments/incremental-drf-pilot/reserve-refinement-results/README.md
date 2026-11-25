# Reserve refinement and working selection

25 November 2026. Completed the user-authorized refinement of the reserve/utilization/computation tradeoff. **Select a 4% reserve as the working configuration and close buffer-size exploration for now.** This is a practical choice within the tested workload, not a universal optimum. The next priority is identifying contexts where the observed improvement in lower-end service warrants the utilization tradeoff; heterogeneous durations and reallocating DRF remain subsequent investigations requiring their own agreed designs.

## Fixed setting and policies

Four previously used independent 100-time-unit traces, 200 initial users, Poisson arrival rate 200, exponential departure hazard 1, initial k = 1.999, the same two-resource demand law and exact capacities. The same 160,359 exogenous events are supplied to all seven policies. The six reserve values are 2.5%, 4%, 5%, 6%, 7.5%, and 10%; ordinary DPDRF is an execution control, not a zero-reserve extension. Including 5% bridges the earlier search. Initial users are pre-existing; this is not an empty-start simulation.

The algorithm is unchanged: compute plain PDRF without flooring k before scaling, make one ascending base-total-dominant-share pass with at most one extra task per user while protecting the chosen reserve, retain h and the pre-extra share of the last successful extension recipient, and use that cutoff to decide newcomer extras. A zero/non-fitting base arrival triggers recomputation; failure of only an extra task keeps the fitting base allocation. Arrivals consume the reserve. Departures release resources and trigger recomputation after a strictly greater than 10% usage drop on every referenced resource. Base PDRF is not reduced to enforce a reserve; exceptions are counted.

No service-guarantee failure occurred; all seven policies serve every observed user positively. Full lifetimes remain censored at the observation horizon. The only reserve exceptions are two occurrences at 10%, reproducing the previous pilot. Simulation computation and binding remain instantaneous. CPU is measured process time in Python, excluding external service observers and output writing, not simulated latency or production performance. Policy measurement order rotates by event.

## Observed tradeoff

Utilization is integrated consumption divided by capacity and common operating time; the table reports percentages. CPU and counts below are totals over all four trajectories (400 time units). Starts/stops exclude initialization, fitting newcomer assignments, and external departures; they count changes to surviving incumbents at full redistributions.

| Reserve | Resource 1 | Resource 2 | Full recomputations | CPU seconds | Incumbent starts + stops |
|---|---:|---:|---:|---:|---:|
| 2.5% | 94.49% | 86.46% | 1,501 | 2.820 | 48,616 |
| 4% | 93.45% | 85.51% | 929 | 1.930 | 42,247 |
| 5% | 92.99% | 85.13% | 785 | 1.726 | 40,745 |
| 6% | 92.56% | 84.75% | 646 | 1.490 | 37,585 |
| 7.5% | 91.48% | 83.76% | 470 | 1.227 | 31,790 |
| 10% | 90.61% | 83.12% | 384 | 1.126 | 31,391 |

![Reserve refinement](reserve_refinement.png)

## Structure and selection

Utilization increases approximately linearly as reserve decreases, with task-rounding and event-trigger irregularities. Recomputation and controller costs rise more steeply toward small reserves; a log-linear fit is a descriptive summary, not a proved functional law. Task-change totals also rise toward smaller reserves and are retained separately because their execution costs depend on runtime, workload, and hardware. These costs cannot be converted into one objective without specifying their weights. Actual residual capacity is distinct from the configured reserve.

Reducing reserve from 4% to 2.5% gains 1.04 / 0.96 utilization percentage points, but requires 46.2% more controller CPU and 61.6% more recomputations. Moving from 5% to 4% gains 0.46 / 0.37 points for 11.8% more CPU and 3.7% more incumbent task changes. Thus 4% is a reasonable working compromise; no exact knee or optimality theorem is claimed.

Keep switching costs parameterized as C_controller + c_start N_start + c_stop N_stop until a concrete runtime is selected. No additional reserve runs are planned for this study checkpoint. A different deployment may legitimately choose another point. No computational-speed advantage over incremental DRF is established by these measurements.

## Validation and evidence

The independent Fraction-based reference passes 10,500 transitions across ordinary DPDRF and all six reserves, exercising 126 exact cutoff ties, 183 non-fitting extras with feasible base service, and 187 arrivals with no saved cutoff. All four historical trace hashes and plain-DPDRF results match. The twelve repeated 5%/7.5%/10% policy trajectories reproduce historical utilization and all discrete counters exactly; CPU is measured again. Raw per-user observation windows agree for 80,971 users across seven policies, and 56 independent resource-integral checks reconstruct utilization from task-service integrals.

`summary.json` retains per-run and pooled results and parameters; `validation.json` records checks; `tradeoff.csv` holds the table; `decision.json` holds the selection and descriptive regressions. Raw `users.csv`, `events.csv.gz`, and `full_allocations.csv` are preserved in verified split ZIP parts. Follow [archive assembly instructions](../README.md#raw-archives), substituting `reserve-refinement-results`. No additional simulated workload is needed for validation or plotting.

Reproduction commands (run simulations only after user confirmation):

```bash
python experiments/incremental-drf-pilot/run_reserve_search.py --output /tmp/dpdrf-reserve-rerun --reserves 0.025 0.04 0.05 0.06 0.075 0.10
python experiments/incremental-drf-pilot/validate_reserve_refinement.py
python experiments/incremental-drf-pilot/analyse_reserve_refinement.py
```

The analysis and validation read the recorded `reserve-refinement-results` directory; the first command intentionally writes a separate directory. Core scripts use the standard library; postprocessing uses NumPy and Matplotlib. The complete run, including final CSV writing, took approximately 46 seconds in this execution.
