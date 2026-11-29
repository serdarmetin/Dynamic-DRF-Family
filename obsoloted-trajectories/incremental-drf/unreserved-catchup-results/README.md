# Unreserved extended DPDRF: matched catch-up

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

**Later complete comparison:** [four-policy report](../unreserved-sweep-results/README.md) and [updated plots](../unreserved-sweep-results/SCATTERPLOTS.md). Original results below are retained.

27 November 2026. Authorized small follow-up, using the **current cutoff arrival rule** with zero extension reserve. The comparison includes reserved DPDRF, unreserved DPDRF, resetting DRF and non-resetting DRF. No-reserve means no protected residual target; rounding and the one-pass limit can still leave capacity unused.

## Matched design

Reuse the first sweep's middle reference demand spread (0.15), capacity multipliers 1 and 4, both independent repetitions, all initial demands, exact capacities and arrival/departure traces. Each trajectory has 200 initial users, Poisson arrivals at 200 per normalized unit, exponential mean session one unit, and a 10-unit horizon. Baseline initial k is 1.5 (6 at 4× capacity). Zero-cost, one-second and one-minute time mappings give 12 new policy trials. The three existing comparator policies and their numerical results are reused.

Only the extension reserve changes to zero. Keep base PDRF, one ascending base-share extension pass, at most one extra task per user, pre-extra cutoff arrivals, net incumbent changes and the 10% departure-drop trigger. The default 7.5% parameterization is replayed in all 12 conditions and checked exactly against saved metrics. The zero-cost unreserved policy is independently checked against the existing Policy engine in all four workloads.

The saved CPU calibration anchors the clock. Paired full-kernel microbenchmarks (30 post-warmup measurements per variant at populations 100/200/400, alternating order) estimate unreserved/reserved cost ratios; apply those ratios only to the saved full-DPDRF cost. Dispatch and DRF costs remain unchanged. This accounts for the extension's changed number of grants without replacing historical timings with measurements from a later machine session. These are prototype timing assumptions, not production benchmarks; raw calibration samples and adjustment ratios are retained.

## Comparison

Utilization uses total physical capacity as denominator and integrates the full observation window, including computation. Rows below average two equal-length repetitions. Full recomputations exclude initialization. Mean waiting is absolute time, includes zero waits among served completed users, and reports unserved departures separately. Starts include direct admissions and post-initial scheduler additions; stops exclude external departures.

### One-second mean sessions

<table>
<thead><tr><th>Capacity</th><th>Policy</th><th>Utilization R1 / R2</th><th>Full recomputations</th><th>Controller busy</th><th>Starts / stops</th><th>Mean wait (ms)</th><th>Unserved</th></tr></thead>
<tbody>
<tr><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>85.12% / 90.12%</td><td>12.5</td><td>0.202%</td><td>6082 / 548</td><td>0.1282</td><td>1 / 4003</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.47% / 94.48%</td><td>292.5</td><td>3.244%</td><td>7084 / 1312</td><td>0.2735</td><td>2 / 4003</td></tr>
<tr><td>Resetting DRF</td><td>88.33% / 93.03%</td><td>1634.0</td><td>18.205%</td><td>983809 / 978092</td><td>0.3528</td><td>1 / 4003</td></tr>
<tr><td>Non-resetting DRF</td><td>98.64% / 99.74%</td><td>0.0</td><td>4.383%</td><td>7836 / 0</td><td>12.3005</td><td>44 / 4003</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>86.48% / 91.12%</td><td>16.0</td><td>0.198%</td><td>24292 / 1509</td><td>0.1075</td><td>1 / 4003</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.39% / 94.40%</td><td>257.0</td><td>3.003%</td><td>26174 / 2846</td><td>0.2696</td><td>2 / 4003</td></tr>
<tr><td>Resetting DRF</td><td>77.59% / 81.89%</td><td>1218.0</td><td>39.171%</td><td>2974208 / 2953620</td><td>0.2691</td><td>1 / 4003</td></tr>
<tr><td>Non-resetting DRF</td><td>96.83% / 99.17%</td><td>0.0</td><td>4.712%</td><td>26862 / 0</td><td>4.9330</td><td>24 / 4003</td></tr>
</tbody>
</table>

![Session-average service](average-one_second.png)

![Accumulated service](accumulated-one_second.png)

### One-minute mean sessions

<table>
<thead><tr><th>Capacity</th><th>Policy</th><th>Utilization R1 / R2</th><th>Full recomputations</th><th>Controller busy</th><th>Starts / stops</th><th>Mean wait (ms)</th><th>Unserved</th></tr></thead>
<tbody>
<tr><td rowspan="4">×1</td><td>DPDRF, 7.5% reserve</td><td>85.12% / 90.12%</td><td>12.5</td><td>0.003%</td><td>6082 / 549</td><td>0.1277</td><td>0 / 4003</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.52% / 94.53%</td><td>288.0</td><td>0.053%</td><td>7086 / 1308</td><td>0.2528</td><td>0 / 4003</td></tr>
<tr><td>Resetting DRF</td><td>93.22% / 98.13%</td><td>1987.0</td><td>0.366%</td><td>1195301 / 1189292</td><td>0.3787</td><td>0 / 4003</td></tr>
<tr><td>Non-resetting DRF</td><td>98.74% / 99.75%</td><td>0.0</td><td>0.075%</td><td>7844 / 0</td><td>722.9293</td><td>45 / 4003</td></tr>
<tr><td rowspan="4">×4</td><td>DPDRF, 7.5% reserve</td><td>86.48% / 91.13%</td><td>16.0</td><td>0.003%</td><td>24293 / 1510</td><td>0.1070</td><td>0 / 4003</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.71% / 94.72%</td><td>293.5</td><td>0.057%</td><td>26677 / 3280</td><td>0.2701</td><td>0 / 4003</td></tr>
<tr><td>Resetting DRF</td><td>92.60% / 97.73%</td><td>1970.0</td><td>1.050%</td><td>4804578 / 4780346</td><td>0.4276</td><td>0 / 4003</td></tr>
<tr><td>Non-resetting DRF</td><td>96.92% / 99.19%</td><td>0.0</td><td>0.080%</td><td>26969 / 0</td><td>296.8939</td><td>24 / 4003</td></tr>
</tbody>
</table>

![Session-average service](average-one_minute.png)

![Accumulated service](accumulated-one_minute.png)

## Interpretation

Removing the reserve raises utilization by about 2.9–4.6 percentage points per resource in these finite-time conditions, with roughly 16–23 times as many full attempts as reserved DPDRF. Modeled controller occupancy rises from about 0.2% to 3.0–3.2% at the one-second mapping. Scheduler-induced stops also rise, but remain far below the release-all comparator's counts.

At the one-second mapping, unreserved DPDRF exceeds resetting DRF's mean utilization at both tested capacities, while using substantially less controller time and fewer task changes. At the one-minute mapping, resetting DRF retains a utilization advantage. Unreserved DPDRF therefore provides a useful fourth comparator: the zero-reserve allocation method has a benefit distinct from the additional computation savings obtained by protecting a buffer. This does not require removing incidental rounding and demand-mix residuals.

The service plots retain tight session-average distributions for both DPDRF variants; the fifth-percentile accumulated service is modestly higher without the reserve in these pooled cases. This is descriptive, not a proof of equal fairness or universal improvement. Mean admission waiting rises when the reserve is removed and does not uniformly beat resetting DRF at every setting. No further reserve value was optimized or selected.

## Buffer accounting and service

The next table separates the residual immediately after full allocations (held as a duration-weighted reference until the next completion, excluding startup before the first completion) from the actual rolling residual. Their difference describes net subsequent depletion or accumulation, not a causal decomposition of every resource release. Unreserved residual includes demand-mix slack and final integer rounding. Neither reserve setting permanently removes capacity from admission.

Fifth-percentile accumulated service gives each completed user equal weight, including zero service. J below uses normalized mean-session time units (multiply by 1 or 60 for seconds); it is distinct from session-average share and resource utilization.

<table>
<thead><tr><th>Timescale</th><th>Capacity</th><th>DPDRF reserve</th><th>Post-full residual R1 / R2</th><th>Rolling residual R1 / R2</th><th>J fifth percentile (%)·time unit</th></tr></thead>
<tbody>
<tr><td rowspan="4">one_second</td><td rowspan="2">×1</td><td>7.5%</td><td>15.02% / 8.81%</td><td>14.88% / 9.88%</td><td>0.02911</td></tr>
<tr><td>0%</td><td>7.98% / 2.51%</td><td>10.53% / 5.52%</td><td>0.02974</td></tr>
<tr><td rowspan="2">×4</td><td>7.5%</td><td>12.48% / 7.07%</td><td>13.52% / 8.88%</td><td>0.02672</td></tr>
<tr><td>0%</td><td>7.69% / 2.52%</td><td>10.61% / 5.60%</td><td>0.02864</td></tr>
<tr><td rowspan="4">one_minute</td><td rowspan="2">×1</td><td>7.5%</td><td>14.97% / 8.75%</td><td>14.88% / 9.88%</td><td>0.02911</td></tr>
<tr><td>0%</td><td>7.74% / 2.26%</td><td>10.48% / 5.47%</td><td>0.02997</td></tr>
<tr><td rowspan="2">×4</td><td>7.5%</td><td>12.37% / 7.02%</td><td>13.52% / 8.87%</td><td>0.02672</td></tr>
<tr><td>0%</td><td>7.44% / 2.28%</td><td>10.29% / 5.28%</td><td>0.02899</td></tr>
</tbody>
</table>

## Scope, validation and reproduction

This is a two-capacity, single-demand-spread catch-up, not a full new sweep or a duration-heterogeneity experiment. Two workload repetitions support descriptive comparisons, not final uncertainty claims. All four policies use exactly the same completed-user cohorts in every condition; initial users and zero-service users are retained, right-censored sessions are excluded from completed-session distributions. Both measures use equal user weights. No PDRF service-guarantee failure occurred; all lifetimes are censored at 10 units. Cohort, feasibility, service-integral, trace-hash, saved-control replay and independent zero-cost oracle checks passed.

- `comparison.csv`: all 24 capacity/timing/policy aggregate cells, including zero-cost controls, service, absolute waits, operations and residual accounting.
- `summary.json`: per-run unreserved outcomes; the source sweep retains per-run comparators.
- `validation.json`, `protocol.json` and per-case `calibration.json`/`workload.json`: checks and exact reproduction settings.
- `raw_outputs.zip`: unreserved per-user records and full-allocation logs; original comparator records remain in the source sweep archive.
- Plots: one completed user per point, with zero service included. Accumulated-service plots convert normalized time to seconds.

Reproduction from the repository root (fresh output directory required for the simulation):

```bash
python obsoloted-trajectories/incremental-drf/run_unreserved_catchup.py --output obsoloted-trajectories/incremental-drf/unreserved-catchup-results
python obsoloted-trajectories/incremental-drf/analyse_unreserved_catchup.py
```

Extract both archives before plotting saved data. The runner imports the common timing engine with a reserve parameter whose default remains 7.5%. Starting another workload experiment requires explicit confirmation. Further reserve tuning and heterogeneous-duration experiments were not run by this follow-up.
