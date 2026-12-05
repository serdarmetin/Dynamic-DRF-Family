# Sweep batch 01: demand spread and capacity

> **Superseded experimental trajectory.** Retained for development history; not current comparison evidence. See the [archive overview](../../README.md).

> **Historical results — 28 November 2026 review.** These runs used the earlier resetting-DRF implementation, which includes an unwanted departure-induced utilisation-drop reset. Corrected implementation, timing review, calibration, and replacement comparisons are pending. The one-minute common-time-scaling condition is removed from the revised study. This report and its raw data are preserved unchanged below for provenance; see the [current roadmap](../../../docs/archive/ROADMAP.md).

**Later complete comparison:** [four-policy report](../unreserved-sweep-results/README.md) and [updated plots](../unreserved-sweep-results/SCATTERPLOTS.md). Original results below are retained.

27 November 2026. First numerical sweep batch under the consolidated three-policy frame. This is an initial resolution pass, not the final replication/long-horizon study.

## Design

Reference demand spread parameters 0.05, 0.15 and 0.25; capacity multipliers 1×, 2× and 4× (initial k = 1.5, 3 and 6); two independent replicate blocks. Each replicate regenerates its 200-user initial demand pool and newcomer demands. Capacities are recalibrated by bisection for each pool and then fixed during the trajectory. Reference generation center 0.5 and integer grid 10,000 are unchanged. Report actual dominant-share CV in calibration_comparison.csv: the generator parameter is not the post-calibration dominant-share standard deviation.

Poisson arrivals remain 200/unit and exponential mean residence remains one unit. All policies share each demand/session trace. Capacity conditions reuse the same trace; spread conditions use paired random seeds and the same temporal shocks. There are two independent replicate blocks, not 18 independent replicates. Each case has a 10-unit horizon, zero-computation controls, a one-second mapping, and a one-minute mapping. The mappings scale both interarrivals and residence; changing population load independently is reserved for later batches.

The three policies and finite-time event semantics are unchanged from the timing pilots. DPDRF uses the one-pass cutoff extension with nominal 7.5% reserve and a 10% departure trigger. Base PDRF is never reduced to impose a hard residual fraction. DRF has no reserve; the resetting comparator releases all incumbent allocations on a trigger, while the non-resetting comparator never resets after initialization. Task execution changes remain instantaneous and are counted separately. Costs are recalibrated for each workload/capacity using the shared Python kernels.

## Mean utilization

At 4× capacity and one-second sessions, DPDRF improves mean utilization over resetting DRF by 3.14–16.71 percentage points across the spread/resource cells. Each of those resource cells favors DPDRF in both replicates. At the one-minute mapping, resetting DRF has higher mean utilization in 18 of 18 resource cells. Non-resetting DRF retains high utilization across the batch. Demand spread shifts the observed crossover; two replicates are insufficient for an exact boundary.

Each table entry pools equal 10-unit horizons from two replicates. Values are resource 1 / resource 2 percentages. Per-replicate minima, maxima and sample standard deviations are in comparison.csv; two replicates do not support a precise confidence interval or a universal crossover estimate.

<table>
<thead>
<tr><th>Spread</th><th>Capacity</th><th>Timescale</th><th>DPDRF</th><th>Resetting DRF</th><th>Non-resetting DRF</th></tr>
</thead>
<tbody>
<tr><td rowspan="6">0.05</td><td rowspan="2">1×</td><td>1 s</td><td align="right">88.36% / 90.62%</td><td align="right">92.37% / 94.84%</td><td align="right">99.68% / 99.69%</td></tr>
<tr><td>60 s</td><td align="right">88.36% / 90.62%</td><td align="right">95.92% / 98.54%</td><td align="right">99.67% / 99.67%</td></tr>
<tr><td rowspan="2">2×</td><td>1 s</td><td align="right">88.28% / 89.70%</td><td align="right">89.13% / 90.86%</td><td align="right">99.42% / 99.39%</td></tr>
<tr><td>60 s</td><td align="right">88.36% / 89.76%</td><td align="right">95.62% / 97.48%</td><td align="right">99.39% / 99.28%</td></tr>
<tr><td rowspan="2">4×</td><td>1 s</td><td align="right">87.16% / 88.61%</td><td align="right">84.01% / 85.47%</td><td align="right">99.16% / 98.89%</td></tr>
<tr><td>60 s</td><td align="right">87.50% / 88.94%</td><td align="right">95.25% / 96.89%</td><td align="right">99.14% / 98.95%</td></tr>
<tr><td rowspan="6">0.15</td><td rowspan="2">1×</td><td>1 s</td><td align="right">85.12% / 90.12%</td><td align="right">88.33% / 93.03%</td><td align="right">98.64% / 99.74%</td></tr>
<tr><td>60 s</td><td align="right">85.12% / 90.12%</td><td align="right">93.22% / 98.13%</td><td align="right">98.74% / 99.75%</td></tr>
<tr><td rowspan="2">2×</td><td>1 s</td><td align="right">85.70% / 90.44%</td><td align="right">83.94% / 88.57%</td><td align="right">97.77% / 99.55%</td></tr>
<tr><td>60 s</td><td align="right">85.69% / 90.43%</td><td align="right">92.95% / 98.03%</td><td align="right">97.81% / 99.55%</td></tr>
<tr><td rowspan="2">4×</td><td>1 s</td><td align="right">86.48% / 91.12%</td><td align="right">77.59% / 81.89%</td><td align="right">96.83% / 99.17%</td></tr>
<tr><td>60 s</td><td align="right">86.48% / 91.13%</td><td align="right">92.60% / 97.73%</td><td align="right">96.92% / 99.19%</td></tr>
<tr><td rowspan="6">0.25</td><td rowspan="2">1×</td><td>1 s</td><td align="right">87.84% / 88.06%</td><td align="right">87.18% / 87.31%</td><td align="right">98.74% / 99.05%</td></tr>
<tr><td>60 s</td><td align="right">87.68% / 87.88%</td><td align="right">95.67% / 95.95%</td><td align="right">98.76% / 99.02%</td></tr>
<tr><td rowspan="2">2×</td><td>1 s</td><td align="right">88.40% / 88.55%</td><td align="right">80.82% / 80.83%</td><td align="right">97.47% / 98.58%</td></tr>
<tr><td>60 s</td><td align="right">88.41% / 88.56%</td><td align="right">95.50% / 95.72%</td><td align="right">97.59% / 98.60%</td></tr>
<tr><td rowspan="2">4×</td><td>1 s</td><td align="right">89.16% / 89.28%</td><td align="right">72.66% / 72.56%</td><td align="right">96.68% / 98.20%</td></tr>
<tr><td>60 s</td><td align="right">89.03% / 89.14%</td><td align="right">95.04% / 95.13%</td><td align="right">96.75% / 98.24%</td></tr>
</tbody>
</table>

![Utilization differences by spread, capacity, and timescale](utilization_regions.png)

Positive cells favor DPDRF over the specified resetting DRF adaptation. These are averages over two replicate blocks. paired_effects.csv reports within-replicate differences, their ranges, and how many replicates favor DPDRF; it does not treat the paired capacity/spread cells as independent replicates. Zero-cost controls are retained in comparison.csv so allocation differences are distinguishable from the net effect of scheduling time. The figures do not establish a universal threshold, and the non-resetting comparator remains a separate control against attributing release/refill costs to iterative allocation inherently.

![Modeled controller work](controller_regions.png)

## Service, response and variation

comparison.csv records equally weighted completed-user accumulated-service minima, lower percentiles, median and p90, with session-average dominant-share measures kept separate. Waiting is measured in absolute physical seconds among served completed users, including zero waits; p95/p99 and unserved departures are separate. Initial users are identified and incomplete users remain in raw records. Pooled service distributions combine completed users; uncertainty summaries are computed at the independent replicate level. The file also records actual rolling residuals, duration-matched post-full residual references, and counts of full allocations leaving less than 7.5% on any resource. Those references exclude startup before the first completed fill and are not counterfactual allocations.

Per-case summary files additionally record completed allocation-interval duration and utilization variation, attempt rates, successful-recomputation start/stop counts, and terminal utilization. In this finite-time model those intervals run between full allocation completions; they are not silently identified with the analytical model’s intervals ending at recomputation attempts. Startup and unfinished final intervals contribute to total utilization but are excluded from completed-interval means. Non-resetting DRF has no subsequent full-recomputation intervals, so those summaries are absent rather than invented.

## Response-time cohorts

Startup and newcomer response are reported separately, without discarding either cohort. In this short horizon about a tenth of completed users belong to the simultaneous initial pool. Their first-service delays include initialization, so all-user tail statistics need not describe ordinary arrival admission. The table counts settings (of nine spread/capacity cells) where DPDRF has a lower statistic; it is descriptive, not nine independent trials. Unserved users remain separate counts, not assigned an artificial finite first-service wait.

<table>
<thead>
<tr><th>Cohort</th><th>Timescale</th><th>Statistic</th><th>Lower than resetting DRF</th><th>Lower than non-resetting DRF</th></tr>
</thead>
<tbody>
<tr><td rowspan="6">All completed served users</td><td rowspan="3">1 s</td><td>mean</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p95</td><td align="right">0/9</td><td align="right">9/9</td></tr>
<tr><td>p99</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td rowspan="3">60 s</td><td>mean</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p95</td><td align="right">0/9</td><td align="right">9/9</td></tr>
<tr><td>p99</td><td align="right">0/9</td><td align="right">9/9</td></tr>
<tr><td rowspan="6">Newcomers only</td><td rowspan="3">1 s</td><td>mean</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p95</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p99</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td rowspan="3">60 s</td><td>mean</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p95</td><td align="right">9/9</td><td align="right">9/9</td></tr>
<tr><td>p99</td><td align="right">9/9</td><td align="right">9/9</td></tr>
</tbody>
</table>

Thus response-time claims must name the cohort and statistic. Mean response and newcomer admission tails can improve even when the all-user p95 is worse because of startup. No universal one-full-calculation worst-case bound is inferred from these observations.

## Per-user service scatterplots

The [scatterplot gallery](service-scatterplots/README.md) compares all three policies across the three demand spreads, three capacity multipliers and both physical session timescales. Each dot is one completed user; zero-service users are included. Separate figures show session-average dominant share and accumulated dominant-share service. Identical axes allow comparisons between policies and capacities; both workload repetitions are pooled without duration weighting.

![Session-average service: one-second sessions, capacity ×4](service-scatterplots/average-one_second-capacity-4.png)

![Accumulated service: one-second sessions, capacity ×4](service-scatterplots/accumulated-one_second-capacity-4.png)

These figures describe the service distributions empirically. Accumulated service also depends on residence duration; the session-average view removes that direct duration factor. The gallery documents cohort selection, units and reproduction from saved records.

## Validation and retained data

36 independent zero-time oracle checks passed: plain existing cutoff DPDRF and original incremental DRF were compared in allocations, occupancy and integrated utilization for every case. Integer feasibility, terminal occupancy reconstruction and per-user service-integral identities passed. No service-guarantee failure occurred in this batch; all operating lifetimes are censored at the prescribed horizon. The runner stops on a failure rather than silently aggregate unequal observation windows. The focused timing validator also passes.

Only simulator overhead was optimized: identical interpolated operation costs are memoized by population and operation type. This does not change calibrated kernels or event semantics. Completed case outputs are checkpointed before the next case begins. Historical pilots are untouched.

Each case directory holds the exact workload/capacities, calibration, detailed summary and oracle validation. Workload directories hold initial integer demands, capacity-ratio calibration and traces. Compressed raw user records, full-allocation records and shared traces are stored in verified raw_outputs.zip parts. summary.json is a compact index and aggregate; detailed per-case summaries retain the original trial metrics. The postprocessor does not execute allocation policies.

Run the shared archive assembler with --results pointing here before extracting raw_outputs.zip. The batch runner and postprocessor are run_sweep_batch.py and analyse_sweep_batch.py in the parent directory. Reproduction requires a fresh output directory and recalibrates costs; recorded timed trajectories are specified by their saved calibration. Exact zero-cost controls are deterministic.

This batch resolves demand-spread/capacity interaction at one arrival/departure population regime and two physical time mappings. More independent repetitions, longer horizons and targeted event-intensity/duration series remain before manuscript-level robustness claims. No new buffer optimization or hardware switching-cost model was introduced.
