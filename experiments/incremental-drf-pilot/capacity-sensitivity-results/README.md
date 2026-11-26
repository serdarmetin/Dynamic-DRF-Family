# Initial capacity sensitivity pilot

26 November 2026. Four matched workload traces at initial k = 1.001, 1.5, and 1.999. This pilot selects a capacity setting for broader sweeps; it does not optimize capacity or reserve.

## Design

The same 200 initial integer demand vectors, calibrated capacity ratio, and four exogenous arrival/departure traces as the earlier reserve refinement. Only capacity scale changes. Poisson arrivals 200 per time unit; exponential sessions of mean 1; requested horizon 100 per run; reference demand center 0.5 and spread 0.15. Newcomers may exceed the initial maximum dominant share. Current extended DPDRF uses the pre-extra cutoff, a one-pass extension protecting 7.5% reserve, and the 10% relative-drop departure trigger. No alternative policy is run.

Each setting stops at its own first failed full-subcycle service guarantee, or horizon. Additional common-prefix summaries stop all three at the earliest failure per trace. The two surviving settings also have an identical full 100-unit horizon per trace.

## Full observed operation

| Initial k | Failures / runs | Total observed time | Utilization R1 | Utilization R2 | Full attempts | Attempts / time | Incumbent starts | Incumbent stops | Event CPU (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.001 | 4/4 | 1.1538 | 95.03% | 94.40% | 6 | 5.200 | 6 | 62 | 0.0071 |
| 1.5 | 0/4 | 400.0000 | 91.75% | 83.61% | 517 | 1.292 | 6,145 | 22,279 | 1.2751 |
| 1.999 | 0/4 | 400.0000 | 91.48% | 83.76% | 470 | 1.175 | 6,903 | 24,887 | 1.1828 |

The 1.001 row covers short lifetimes and must not be interpreted as a full-horizon utilization improvement. All four failures were arrival-triggered. Failure times were 0.1930, 0.3471, 0.0983, and 0.5154 mean-session units. A full PDRF guarantee failure is not proof of physical inability to assign one task to each user. All eight runs at the other two settings are right-censored at 100.

## Actual buffer after initialization

| Initial k | R1 residual | R2 residual |
|---|---:|---:|
| 1.001 | 7.502% | 7.555% |
| 1.5 | 7.503% | 7.515% |
| 1.999 | 7.501% | 7.795% |

The extension brings the initial residual close to 7.5% at every tested setting, including the lower boundary. Capacity scale nevertheless changes the margin for retaining the full-subcycle guarantee when the population changes. Thus initial buffer fraction and guarantee robustness are distinct. Actual post-full residuals later need not equal 7.5% on every resource.

For k = 1.5 and 1.999, duration-weighted post-full utilization references are respectively 92.413% / 82.724% and 92.352% / 82.734%. These references hold each full allocation occupancy over its subsequent interval; they are accounting references, not counterfactual allocations.

## Matched common prefixes across all three settings

| Initial k | Common observed time | Utilization R1 | Utilization R2 | Full attempts |
|---|---:|---:|---:|---:|
| 1.001 | 1.1538 | 95.03% | 94.40% | 6 |
| 1.5 | 1.1538 | 93.82% | 93.44% | 1 |
| 1.999 | 1.1538 | 92.97% | 92.38% | 2 |

These short prefixes primarily describe initialization and cannot establish long-run utilization.

## Interpretation

The two surviving settings differ by +0.276 percentage points on R1 and -0.155 points on R2 when moving from 1.999 to 1.5. At 1.5 there are 10% more full attempts (517 versus 470), but fewer incumbent starts (6,145 versus 6,903) and stops (22,279 versus 24,887). The buffer extension makes their utilization very similar in this pilot. Initial k = 1.5 is a reasonable proposed fixed setting for the sweeps; confirmation is separate from this report. This is four traces at one demand composition, not evidence that capacity is irrelevant generally.

CPU timing measures policy event transitions, excluding logging and independent occupancy reconstruction. These single Python executions are diagnostic, not production hardware or task-switch latency measurements. Counts exclude initialization and direct arrival/departure operations; the final failed attempt is included, without applying its candidate allocation.

## Validation and retained files

Exact initial k checks, positive live allocations, resource feasibility, and independent occupancy reconstruction at every successful event all passed. All four 1.999 traces exactly reproduce the earlier 7.5% reserve refinement integrals and operation counters. Trace hashes match. Summary JSON includes per-run own-stop and common-prefix statistics, exact capacities and initial demands.

Run `python experiments/incremental-drf-pilot/run_capacity_sensitivity.py` from the repository root to reproduce into a fresh results directory. The script refuses to overwrite existing results.

Raw event logs are archived in verified parts. Reassemble with `python experiments/incremental-drf-pilot/assemble_raw.py --results experiments/incremental-drf-pilot/capacity-sensitivity-results`, then extract `raw_outputs.zip`. The ZIP contains events.csv.gz; full_allocations.csv, summary.json, and validation.json are stored directly. No further workload experiments were run.
