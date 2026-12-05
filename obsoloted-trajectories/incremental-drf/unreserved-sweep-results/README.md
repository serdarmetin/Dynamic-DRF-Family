# Four-policy DPDRF/DRF comparison

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

> **Historical results — 28 November 2026 review.** These runs used the earlier resetting-DRF implementation, which includes an unwanted departure-induced utilisation-drop reset. Corrected implementation, timing review, calibration, and replacement comparisons are pending. The one-minute common-time-scaling condition is removed from the revised study. This report and its raw data are preserved unchanged below for provenance; see the [current roadmap](../../../docs/archive/ROADMAP.md).

27 November 2026. Completed catch-up: **42 additional unreserved trials**, combined with 12 saved catch-up trials and 162 original comparator trials (216 policy trials).

## Design

Three reference demand spreads (0.05, 0.15, 0.25), capacity scales 1×/2×/4×, two independent replicate blocks and three timing conditions (zero, one-second and one-minute mean residence). Each workload starts with 200 users, Poisson arrivals at 200 per normalized unit, independent exponential sessions of mean one unit, and horizon 10 units. Reference demand spread is distinct from the actual dominant-share standard deviation.

All policies share declared integer demands, exact capacities and event traces. Zero-reserve DPDRF retains the one-pass extension, current pre-extra cutoff arrivals, net incumbent changes and 10% departure-drop trigger. No-reserve removes the protected target, not incidental rounding or demand-mix residuals.

Original comparator trials and the initial twelve catch-up trials are reused. New cases run in GitHub Actions. Paired unreserved/reserved full-kernel timing ratios adjust only saved full-DPDRF costs; dispatch and DRF costs remain unchanged. This preserves the saved calibration anchor across machines. Raw paired measurements and exact settings are retained; these are prototype costs, not production measurements.

## Utilization and computation

Total-capacity utilization integrates the full window, including scheduler computation and unfinished intervals. Entries average two equal-length repetitions. Removing the reserve changes utilization by +2.91 to +5.17 percentage points per resource; full-attempt counts are 11.6–24.0 times reserved DPDRF's.

Unreserved DPDRF exceeds resetting DRF's mean utilization in 16/18 resource cells at the one-second mapping and 0/18 at the one-minute mapping. These are descriptive cell counts, not hypothesis tests. Paired repetition ranges and standard deviations are retained in [paired_effects.csv](paired_effects.csv).

### 1-second mean sessions

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>DPDRF, 7.5% reserve R1 / R2</th><th>DPDRF, no reserve R1 / R2</th><th>Resetting DRF R1 / R2</th><th>Non-resetting DRF R1 / R2</th></tr></thead>
<tbody>
<tr><td rowspan="3">0.05</td><td>×1</td><td>88.36% / 90.62%</td><td>92.01% / 94.77%</td><td>92.37% / 94.84%</td><td>99.68% / 99.69%</td></tr>
<tr><td>×2</td><td>88.28% / 89.70%</td><td>91.96% / 93.66%</td><td>89.13% / 90.86%</td><td>99.42% / 99.39%</td></tr>
<tr><td>×4</td><td>87.16% / 88.61%</td><td>91.33% / 92.97%</td><td>84.01% / 85.47%</td><td>99.16% / 98.89%</td></tr>
<tr><td rowspan="3">0.15</td><td>×1</td><td>85.12% / 90.12%</td><td>89.47% / 94.48%</td><td>88.33% / 93.03%</td><td>98.64% / 99.74%</td></tr>
<tr><td>×2</td><td>85.70% / 90.44%</td><td>89.45% / 94.49%</td><td>83.94% / 88.57%</td><td>97.77% / 99.55%</td></tr>
<tr><td>×4</td><td>86.48% / 91.12%</td><td>89.39% / 94.40%</td><td>77.59% / 81.89%</td><td>96.83% / 99.17%</td></tr>
<tr><td rowspan="3">0.25</td><td>×1</td><td>87.84% / 88.06%</td><td>92.79% / 92.95%</td><td>87.18% / 87.31%</td><td>98.74% / 99.05%</td></tr>
<tr><td>×2</td><td>88.40% / 88.55%</td><td>92.63% / 92.87%</td><td>80.82% / 80.83%</td><td>97.47% / 98.58%</td></tr>
<tr><td>×4</td><td>89.16% / 89.28%</td><td>92.24% / 92.39%</td><td>72.66% / 72.56%</td><td>96.68% / 98.20%</td></tr>
</tbody>
</table>

Scheduler busy (% of elapsed time):

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>DPDRF, 7.5% reserve</th><th>DPDRF, no reserve</th><th>Resetting DRF</th><th>Non-resetting DRF</th></tr></thead>
<tbody>
<tr><td rowspan="3">0.05</td><td>×1</td><td>0.242%</td><td>3.288%</td><td>15.163%</td><td>4.402%</td></tr>
<tr><td>×2</td><td>0.222%</td><td>3.484%</td><td>21.001%</td><td>4.480%</td></tr>
<tr><td>×4</td><td>0.171%</td><td>2.729%</td><td>30.526%</td><td>4.597%</td></tr>
<tr><td rowspan="3">0.15</td><td>×1</td><td>0.202%</td><td>3.244%</td><td>18.205%</td><td>4.383%</td></tr>
<tr><td>×2</td><td>0.181%</td><td>3.136%</td><td>26.738%</td><td>4.530%</td></tr>
<tr><td>×4</td><td>0.198%</td><td>3.003%</td><td>39.171%</td><td>4.712%</td></tr>
<tr><td rowspan="3">0.25</td><td>×1</td><td>0.325%</td><td>3.743%</td><td>27.437%</td><td>4.842%</td></tr>
<tr><td>×2</td><td>0.192%</td><td>3.185%</td><td>39.220%</td><td>4.833%</td></tr>
<tr><td>×4</td><td>0.245%</td><td>2.692%</td><td>54.506%</td><td>5.165%</td></tr>
</tbody>
</table>

### 60-second mean sessions

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>DPDRF, 7.5% reserve R1 / R2</th><th>DPDRF, no reserve R1 / R2</th><th>Resetting DRF R1 / R2</th><th>Non-resetting DRF R1 / R2</th></tr></thead>
<tbody>
<tr><td rowspan="3">0.05</td><td>×1</td><td>88.36% / 90.62%</td><td>92.03% / 94.77%</td><td>95.92% / 98.54%</td><td>99.67% / 99.67%</td></tr>
<tr><td>×2</td><td>88.36% / 89.76%</td><td>91.92% / 93.61%</td><td>95.62% / 97.48%</td><td>99.39% / 99.28%</td></tr>
<tr><td>×4</td><td>87.50% / 88.94%</td><td>91.47% / 93.09%</td><td>95.25% / 96.89%</td><td>99.14% / 98.95%</td></tr>
<tr><td rowspan="3">0.15</td><td>×1</td><td>85.12% / 90.12%</td><td>89.52% / 94.53%</td><td>93.22% / 98.13%</td><td>98.74% / 99.75%</td></tr>
<tr><td>×2</td><td>85.69% / 90.43%</td><td>89.61% / 94.67%</td><td>92.95% / 98.03%</td><td>97.81% / 99.55%</td></tr>
<tr><td>×4</td><td>86.48% / 91.13%</td><td>89.71% / 94.72%</td><td>92.60% / 97.73%</td><td>96.92% / 99.19%</td></tr>
<tr><td rowspan="3">0.25</td><td>×1</td><td>87.68% / 87.88%</td><td>92.85% / 93.01%</td><td>95.67% / 95.95%</td><td>98.76% / 99.02%</td></tr>
<tr><td>×2</td><td>88.41% / 88.56%</td><td>92.70% / 92.94%</td><td>95.50% / 95.72%</td><td>97.59% / 98.60%</td></tr>
<tr><td>×4</td><td>89.03% / 89.14%</td><td>92.29% / 92.44%</td><td>95.04% / 95.13%</td><td>96.75% / 98.24%</td></tr>
</tbody>
</table>

Scheduler busy (% of elapsed time):

<table>
<thead><tr><th>Spread</th><th>Capacity</th><th>DPDRF, 7.5% reserve</th><th>DPDRF, no reserve</th><th>Resetting DRF</th><th>Non-resetting DRF</th></tr></thead>
<tbody>
<tr><td rowspan="3">0.05</td><td>×1</td><td>0.004%</td><td>0.055%</td><td>0.293%</td><td>0.075%</td></tr>
<tr><td>×2</td><td>0.004%</td><td>0.058%</td><td>0.437%</td><td>0.076%</td></tr>
<tr><td>×4</td><td>0.003%</td><td>0.050%</td><td>0.722%</td><td>0.078%</td></tr>
<tr><td rowspan="3">0.15</td><td>×1</td><td>0.003%</td><td>0.053%</td><td>0.366%</td><td>0.075%</td></tr>
<tr><td>×2</td><td>0.003%</td><td>0.054%</td><td>0.597%</td><td>0.077%</td></tr>
<tr><td>×4</td><td>0.003%</td><td>0.057%</td><td>1.050%</td><td>0.080%</td></tr>
<tr><td rowspan="3">0.25</td><td>×1</td><td>0.005%</td><td>0.064%</td><td>0.631%</td><td>0.083%</td></tr>
<tr><td>×2</td><td>0.003%</td><td>0.054%</td><td>1.091%</td><td>0.083%</td></tr>
<tr><td>×4</td><td>0.004%</td><td>0.044%</td><td>2.055%</td><td>0.088%</td></tr>
</tbody>
</table>

![Utilization differences](utilization_regions.png)

## Per-user service

The [scatterplot gallery](SCATTERPLOTS.md) covers all capacities, spreads and both physical timescales. Each point is one completed user; initial users and zero service are retained. Both repetitions are pooled with equal user weights. Right-censored sessions are excluded from completed-session distributions. Completed cohorts match across all four algorithms.

Session-average share divides accumulated service by duration. Accumulated service also reflects session duration and is converted to seconds in the plots. These are complementary distributional measurements, not a temporal max-min theorem.

![Session-average service: one-second mean, capacity ×4](average-one_second-capacity-4.png)

![Session-average service: one-minute mean, capacity ×4](average-one_minute-capacity-4.png)

## Allocation changes and admission

Scheduler busy includes initialization and subsequent allocation computation. It excludes execution-side interruption, checkpoint/restore, migration and context-switch delay. Incumbent tasks can continue while DPDRF computes.

Reduced task changes are a separate contribution from reduced scheduler computation. We count starts and stops rather than equating each operation with an operating-system context switch. Applying changes can entail deployment-specific state handling and execution disruption. Those costs are not estimated here; separate operation counts support later assessment.

[Performance tables](PERFORMANCE.md) report full attempts, task starts/stops, absolute mean first-service waiting, unserved departures and fifth-percentile accumulated service. Waiting includes zero waits among served completed users. Unserved departures remain in service distributions. Raw records distinguish initialization, scheduler changes and external departures.

## Buffer accounting

Reserved resources are available to newcomers, so total capacity remains the system utilization denominator. [Supporting residual tables](PERFORMANCE.md#buffer-accounting) distinguish actual rolling residuals from time-weighted post-full residual references. Their difference describes net subsequent depletion or accumulation, not event-by-event attribution. The nominal 7.5% constraint applies to extension extras and is not an exact rolling-buffer target.

## Validation and limitations

All 54 saved-default replay checks (12 reused, 42 new), 18 independent zero-cost unreserved oracle checks, exact trace hashes, feasibility, integral identities and matched-cohort checks passed. No guarantee failure occurred within these 10-unit windows; lifetime observations are censored. Two independent workload blocks support descriptive comparisons, not final uncertainty or production claims. Heterogeneous session durations remain untested.

- [comparison.csv](comparison.csv): all 108 aggregate cells, including zero-cost controls, repetition variation, queues, computation, service, waits, operations and residuals.
- [all_policy_trials.json](all_policy_trials.json): all 216 per-trial metric records; original comparator data are unchanged.
- [summary.json](summary.json), [validation.json](validation.json), [protocol.json](protocol.json): unreserved results, checks and protocol.
- Per-case calibration and workload JSON: exact settings and paired timing measurements.
- Verified split raw archive: unreserved per-user and full-allocation records for all 18 workloads. Shared event traces and comparator records remain in the original sweep archive.

Reproduction requires extracting the source sweep and initial catch-up archives, then running run_unreserved_sweep.py with a fresh output directory and analyse_unreserved_sweep.py. Plotting alone requires extracting this report's archive with the shared assembler. New workload experiments require explicit confirmation; saved-data postprocessing does not launch simulations.
