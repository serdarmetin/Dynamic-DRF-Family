# Heterogeneous session-duration pilot

> **Superseded experimental trajectory.** Retained for the history of a backtracked experimental design, not as current evidence. See the [archive overview](../README.md) and [current roadmap](../../docs/archive/ROADMAP.md). The original report follows; historical conclusions and status statements are dated records.

> **Historical results — 28 November 2026 review.** These runs used the earlier resetting-DRF implementation, which includes an unwanted departure-induced utilisation-drop reset. Corrected implementation, timing review, calibration, and replacement comparisons are pending. The one-minute common-time-scaling condition is removed from the revised study. This report and its raw data are preserved unchanged below for provenance; see the [current roadmap](../../docs/archive/ROADMAP.md).

27 November 2026. Four unchanged allocation policies are compared under an exponential baseline and an 80% short / 20% long arrival mixture. Conditional session durations remain exponential; short mean is 5/14 and long mean is 25/7, giving a 10:1 ratio and overall mean 1. Demand vectors are independent of duration and type. Baseline type labels are assigned identically but have no effect on durations.

## Design and measurement

Reference demand spread 0.15, capacities 1×/4×, two independent workload blocks, one-second and one-minute physical mappings, 200 initial users and Poisson arrival rate 200 per normalized unit. Shared arrivals, initial/new demands, base exponential draws and type labels couple the two duration settings. Every policy receives the identical trace within a setting. The observation horizon is 50 units (14 long-session conditional means). Initial types follow arrival proportions, so the first 10 units are treated as warmup, not an equilibrium initialization.

There are 64 new finite-computation policy trials. The baseline's first 10 units exactly extend the original traces and reproduce all 32 policy/timing prefixes. Twenty-four independent zero-cost checks cover one-unit prefixes. Saved reserved/DRF and unreserved calibration costs are reused unchanged; no cost optimization or new trigger is introduced.

Primary utilization and scheduler occupancy cover time 10–50. Full-window utilization is retained in comparison.csv. Primary service comparisons include only arrivals at time ≥10 whose sessions complete by the common horizon. They use equal user weights, retain zero service and report excluded censored counts. Finite-window completion selects against long sessions; these are completed-cohort results, not unbiased estimates of every future lifetime.

Accumulated service J depends directly on duration. More very short sessions can lower pooled J even if allocation fairness is unchanged. Compare session-average share and within-type accumulated service alongside pooled J; do not interpret raw changes in pooled J alone as a fairness loss.

## Post-warmup system performance

Scheduler busy includes allocation computation only. Execution-side interruption, checkpoint/restore, migration and context-switch delays are excluded; starts/stops are separate operation counts. Counts below average two 40-unit observation windows and exclude initialization/external-departure stops.

### one_second

<table>
<thead><tr><th>Capacity</th><th>Durations</th><th>Policy</th><th>Utilization R1/R2</th><th>Scheduler busy</th><th>Full attempts</th><th>Starts/stops</th></tr></thead>
<tbody>
<tr><td rowspan="8">×1</td><td rowspan="4">exponential</td><td>DPDRF, 7.5% reserve</td><td>84.64% / 90.31%</td><td>0.208%</td><td>55.5</td><td>23930 / 2282</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.30% / 95.25%</td><td>2.855%</td><td>993.0</td><td>27264 / 4476</td></tr>
<tr><td>Resetting DRF</td><td>88.78% / 93.91%</td><td>18.351%</td><td>6553.0</td><td>3930024 / 3907424</td></tr>
<tr><td>Non-resetting DRF</td><td>98.86% / 99.41%</td><td>4.467%</td><td>0.0</td><td>30200 / 0</td></tr>
<tr><td rowspan="4">mixture</td><td>DPDRF, 7.5% reserve</td><td>85.05% / 91.60%</td><td>0.187%</td><td>49.0</td><td>24740 / 2026</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.39% / 96.15%</td><td>2.776%</td><td>972.5</td><td>27672 / 4392</td></tr>
<tr><td>Resetting DRF</td><td>88.37% / 94.47%</td><td>18.295%</td><td>6569.0</td><td>3923339 / 3900794</td></tr>
<tr><td>Non-resetting DRF</td><td>98.58% / 99.38%</td><td>4.417%</td><td>0.0</td><td>21128 / 0</td></tr>
<tr><td rowspan="8">×4</td><td rowspan="4">exponential</td><td>DPDRF, 7.5% reserve</td><td>84.45% / 89.71%</td><td>0.131%</td><td>38.5</td><td>91598 / 3516</td></tr>
<tr><td>DPDRF, no reserve</td><td>88.52% / 94.17%</td><td>2.543%</td><td>850.5</td><td>100404 / 8939</td></tr>
<tr><td>Resetting DRF</td><td>77.81% / 82.56%</td><td>39.305%</td><td>4924.5</td><td>11907224 / 11827944</td></tr>
<tr><td>Non-resetting DRF</td><td>97.15% / 99.05%</td><td>4.778%</td><td>0.0</td><td>104869 / 0</td></tr>
<tr><td rowspan="4">mixture</td><td>DPDRF, 7.5% reserve</td><td>84.86% / 91.19%</td><td>0.163%</td><td>51.0</td><td>94352 / 4738</td></tr>
<tr><td>DPDRF, no reserve</td><td>88.54% / 95.27%</td><td>2.255%</td><td>754.0</td><td>101076 / 8126</td></tr>
<tr><td>Resetting DRF</td><td>77.35% / 83.10%</td><td>39.272%</td><td>4950.0</td><td>11914703 / 11835024</td></tr>
<tr><td>Non-resetting DRF</td><td>96.77% / 98.30%</td><td>4.678%</td><td>0.0</td><td>79176 / 0</td></tr>
</tbody>
</table>

### one_minute

<table>
<thead><tr><th>Capacity</th><th>Durations</th><th>Policy</th><th>Utilization R1/R2</th><th>Scheduler busy</th><th>Full attempts</th><th>Starts/stops</th></tr></thead>
<tbody>
<tr><td rowspan="8">×1</td><td rowspan="4">exponential</td><td>DPDRF, 7.5% reserve</td><td>84.96% / 90.63%</td><td>0.003%</td><td>54.0</td><td>24022 / 2288</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.29% / 95.24%</td><td>0.048%</td><td>1003.5</td><td>27282 / 4500</td></tr>
<tr><td>Resetting DRF</td><td>93.74% / 99.05%</td><td>0.371%</td><td>8015.5</td><td>4806852 / 4782996</td></tr>
<tr><td>Non-resetting DRF</td><td>98.87% / 99.42%</td><td>0.076%</td><td>0.0</td><td>30396 / 0</td></tr>
<tr><td rowspan="4">mixture</td><td>DPDRF, 7.5% reserve</td><td>85.31% / 91.79%</td><td>0.003%</td><td>50.5</td><td>24946 / 2110</td></tr>
<tr><td>DPDRF, no reserve</td><td>89.30% / 96.07%</td><td>0.046%</td><td>961.0</td><td>27602 / 4349</td></tr>
<tr><td>Resetting DRF</td><td>93.30% / 99.63%</td><td>0.369%</td><td>8023.5</td><td>4789599 / 4765658</td></tr>
<tr><td>Non-resetting DRF</td><td>98.69% / 99.32%</td><td>0.075%</td><td>0.0</td><td>21337 / 0</td></tr>
<tr><td rowspan="8">×4</td><td rowspan="4">exponential</td><td>DPDRF, 7.5% reserve</td><td>84.48% / 89.74%</td><td>0.002%</td><td>40.0</td><td>91750 / 3642</td></tr>
<tr><td>DPDRF, no reserve</td><td>88.55% / 94.21%</td><td>0.043%</td><td>865.5</td><td>100646 / 9160</td></tr>
<tr><td>Resetting DRF</td><td>92.99% / 98.53%</td><td>1.058%</td><td>7959.0</td><td>19272230 / 19176224</td></tr>
<tr><td>Non-resetting DRF</td><td>97.13% / 99.02%</td><td>0.082%</td><td>0.0</td><td>105154 / 0</td></tr>
<tr><td rowspan="4">mixture</td><td>DPDRF, 7.5% reserve</td><td>85.11% / 91.48%</td><td>0.003%</td><td>54.0</td><td>94912 / 5042</td></tr>
<tr><td>DPDRF, no reserve</td><td>88.67% / 95.40%</td><td>0.039%</td><td>777.0</td><td>101466 / 8374</td></tr>
<tr><td>Resetting DRF</td><td>92.42% / 99.18%</td><td>1.052%</td><td>7963.5</td><td>19181462 / 19084920</td></tr>
<tr><td>Non-resetting DRF</td><td>96.85% / 98.27%</td><td>0.080%</td><td>0.0</td><td>79367 / 0</td></tr>
</tbody>
</table>

## Service by session type

Mean session-average share for long-type users divided by that for short-type users. Labels are independent negative controls in the baseline; in the mixture they determine conditional duration. The ratio measures observed allocation differences between types, not a temporal max-min theorem. Detailed lower percentiles, waiting times, service integrals and censoring counts are retained in comparison.csv.

<table>
<thead><tr><th>Timing</th><th>Capacity</th><th>Durations</th><th>DPDRF, 7.5% reserve</th><th>DPDRF, no reserve</th><th>Resetting DRF</th><th>Non-resetting DRF</th></tr></thead>
<tbody>
<tr><td rowspan="4">one_second</td><td rowspan="2">×1</td><td>exponential</td><td>1.004</td><td>1.000</td><td>0.995</td><td>1.006</td></tr>
<tr><td>mixture</td><td>0.945</td><td>0.978</td><td>1.011</td><td>2.164</td></tr>
<tr><td rowspan="2">×4</td><td>exponential</td><td>0.999</td><td>0.999</td><td>0.996</td><td>1.010</td></tr>
<tr><td>mixture</td><td>0.996</td><td>0.989</td><td>1.013</td><td>1.672</td></tr>
<tr><td rowspan="4">one_minute</td><td rowspan="2">×1</td><td>exponential</td><td>0.997</td><td>1.000</td><td>0.996</td><td>1.002</td></tr>
<tr><td>mixture</td><td>0.940</td><td>0.975</td><td>0.998</td><td>2.142</td></tr>
<tr><td rowspan="2">×4</td><td>exponential</td><td>0.999</td><td>0.999</td><td>0.996</td><td>1.012</td></tr>
<tr><td>mixture</td><td>0.997</td><td>0.988</td><td>0.997</td><td>1.672</td></tr>
</tbody>
</table>

In this pilot, non-resetting DRF gives long-type sessions 1.67–2.16 times the mean session-average share of short-type sessions under the mixture, versus approximately parity for independent labels in the baseline. The three reallocating policies remain much closer to parity. This supports the predicted duration-related allocation disparity in the non-resetting policy; it is descriptive evidence from two workload blocks, not a universal fairness theorem.

[Detailed service and censoring tables](SERVICE.md) retain both session-average and accumulated-service lower percentiles, rather than substituting the group-mean ratio for the original lower-end service measures.

![Mixture session-average service](average-mixture-one_second-c4.png)

![Baseline session-average service](average-exponential-one_second-c4.png)

The [full gallery](SCATTERPLOTS.md) includes both service measures, capacities and timescales.

## Population and limitations

At fixed arrival rate and mean lifetime, expected long-run active population remains 200. However, long types make up about 71.4% of active users in the mixture despite representing only 20% of arrivals. Baseline long labels make up 20%. Empirical post-warmup composition and sampled duration means/CVs are in workload_statistics.json. A change in active-type composition is an intended consequence of duration heterogeneity, not an increase in offered mean population.

<table>
<thead><tr><th>Duration law</th><th>Repetition</th><th>Sampled mean duration</th><th>Sampled duration CV</th><th>Mean active population, time 10–50</th><th>Long-type population fraction</th></tr></thead>
<tbody>
<tr><td>exponential</td><td>0</td><td>0.996</td><td>1.002</td><td>200.64</td><td>20.15%</td></tr>
<tr><td>mixture</td><td>0</td><td>0.996</td><td>2.108</td><td>201.25</td><td>71.50%</td></tr>
<tr><td>exponential</td><td>1</td><td>0.997</td><td>0.999</td><td>200.90</td><td>19.68%</td></tr>
<tr><td>mixture</td><td>1</td><td>0.979</td><td>2.062</td><td>197.29</td><td>70.64%</td></tr>
</tbody>
</table>

The mean is fixed in expectation. Realized population, demand mix and censoring can differ across duration settings even with shared arrivals and demands; the tables retain those differences rather than asserting exact sample balance.

No service-guarantee failure occurred. Lifetimes remain censored at the 50-unit horizon.

Two repetitions and one demand spread form a pilot. Dependence among users, censoring of long sessions and finite startup history limit inference. These results test the duration-heterogeneity prediction; they do not extend the exponential Markov analysis to the mixture or establish production/AI reliability.

## Data and reproduction

Protocol, per-run summaries, exact capacities/calibrations, traces, true session metadata, user records and full-allocation logs are retained. The verified split raw archive contains compressed traces, session metadata and per-policy records. Extract with the shared assembler before raw-data postprocessing.

Run run_duration_heterogeneity.py with a fresh output directory to reproduce the simulation, and analyse_duration_heterogeneity.py to regenerate this report. New workload runs require explicit confirmation.
