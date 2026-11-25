# Numerical checkpoint

The original analytical core and early pilots use plain PDRF. Later, explicitly identified experiments add a one-pass extension, a reserved buffer, and cutoff-based newcomer allocations; these do not replace the original analysis implicitly. The separate one-resource literature comparison retains its published competitor's continuous allocation rule. All allocations use declared integer demands. Utilization is allocated capacity divided by total capacity, integrated over time. The [model document](../DPDRF-model.md) holds the research roadmap; this index records completed experiments.

The [25 November checkpoint](../docs/checkpoint-2026-11-25.md) is the current decision record. The current direct baseline is non-preemptive incremental DRF with skipping; fresh PDRF remains a diagnostic comparison. New numerical experiments require explicit user confirmation.

## Experiments

| Report | Question and scope | Recorded outcome |
|---|---|---|
| [Capacity-to-buffer calibration](capacity-buffer-pilot/README.md) | Fixed 200-user demand set; 1,001 capacity settings from k = 1 to 2 | Residuals have task-rounding jumps; capacity is not a monotone proxy for buffer size. |
| [Original-policy dynamic pilot](low-buffer-recomputation-pilot/README.md) | 32 independent trajectories, each observed to time 100 | 33 recomputations; pooled utilization 75.95% / 69.71%; all lifetimes censored. |
| [Original run 0 extended](failure-time-extension/README.md) | Same trajectory and streams, extended under a 150-second execution limit | 192,088.869 simulated time units; 2 recomputations; utilization 61.72% / 56.84%; no observed failure. |
| [10% departure-trigger pilot](utilization-trigger-pilot/README.md) | Same initial state and streams as run 0, with an additional trigger; 140-second simulation budget | 46,307,328 events; 43,468 recomputations; utilization 85.62% / 78.46%; no observed failure. |
| [Matched fresh-PDRF pilot](matched-pdrf-pilot/README.md) | Four shared 100-time-unit trajectories; three policies, same workload and capacities | Current DPDRF 85.92% / 79.31% versus fresh PDRF 85.70% / 79.20%; 142 versus 160,359 full recomputations; no observed failures. |
| [Continuous weighted-fairness screen](continuous-weighted-pilot/README.md) | One resource; four event streams and eight independent algorithm phases per stream; continuous competitor left unrounded | Integer DPDRF 88.05% versus continuous method 50.19% utilization; 52.75 versus 304.50 full updates per 100-time-unit trajectory; similar repeated mean CPU cost per event. |
| [Incremental-DRF service pilot](incremental-drf-pilot/README.md) | Four matched 100-unit traces; no incumbent preemption in DRF | DPDRF utilization 85.92% / 79.31% versus 99.50% / 98.37%; higher minimum and lower-tail service under DPDRF; 658 completed DRF users depart unserved. |
| [Extended-PDRF pilot, historical nearest arrivals](incremental-drf-pilot/extended-results/README.md) | Ordinary DPDRF, unreserved extension, 7.5% reserve, and incremental DRF | Unreserved extension has 8,151 full recomputations and is dropped as a candidate. Reserved extension improves utilization; nearest arrivals are later superseded. |
| [Cutoff-arrival reserve search](incremental-drf-pilot/reserve-search-results/README.md) | Ordinary control and 5%, 7.5%, 10% reserves on the same four traces | 5% attains 92.99% / 85.13% utilization at 2.65 times control CPU; no unique optimal reserve established. |
| [Reserve tradeoff regressions](incremental-drf-pilot/reserve-refinement-results/README.md) | Six reserve levels on the same four traces; ordinary DPDRF control | Reserve choice depends on use case; plots separate post-full/rolling utilization, controller CPU, task starts, and task stops. Further reserve runs paused. |

The original long-run extension is not an additional independent baseline replicate. The departure-trigger pilot is one policy trajectory sharing exogenous streams with baseline run 0. Counts of events and simulated duration do not replace independent workload replication.

## Shared dynamic configuration

There are two resources and 200 initial users, with the static pilot's calibrated capacity ratio and initial k = 1.999. Initial residual fractions are approximately 13.93% and 13.47%. Arrivals are Poisson at rate 200; each user has an independent exponential session of mean 1. Thus initial expected departure intensity is also 200, while subsequent departure intensity is the current population size. Capacities stay fixed.

New declared demands follow the same reference-grid law as the initial sample. Reference normal-shaped parameters are center 0.5 and spread 0.15; final dominant-share statistics are recorded after capacity calibration. These are controlled synthetic settings, not calibrated server statistics.

The original arrival-only pilot retains its target after departures. The current policy additionally recomputes when a departure leaves a nonempty system with both resource allocations strictly below 90% of their respective post-recomputation references. Every successful full allocation resets the references. Either policy stops before applying a full allocation with k < 1.

## Matched policy comparison

The earlier two-policy comparison below uses exactly the first 100 time units and 40,537 arrival/departure events of run 0. The new matched pilot extends that comparison to fresh PDRF and four trajectories.

| Policy | Arrival-triggered recomputations | Departure-triggered recomputations | Resource 1 utilization | Resource 2 utilization |
|---|---:|---:|---:|---:|
| Original | 1 | 0 | 77.27% | 71.06% |
| With 10% departure trigger | 16 | 15 | 85.93% | 79.01% |

The variant raises allocated utilization by approximately 8.65 and 7.95 percentage points in this prefix, with more recomputations of both types. In its longer censored observation, it averages one full recomputation per 1,065.32 events. Unequal-horizon averages in the experiment table are descriptive, not a matched estimate of policy effect. The subsequent [matched fresh-PDRF pilot](matched-pdrf-pilot/README.md) compares four trajectories over common horizons; it should be used for the initial fresh-PDRF comparison.

## Interpretation and averaging

Residual capacity demonstrably serves newcomers between full allocations. In the original long trajectory, retaining a lower target after recomputation also permits prolonged lower utilization after departures. The experimental departure trigger addresses that behavior in the observed workload. Threshold choice, robustness across demand spreads, computation-time savings, and service-guarantee lifetime remain open.

No observed trajectory reaches first service-guarantee failure. Reported operating times and final allocation intervals are right-censored; complete mean lifetime and complete mean interval duration are not established. The 32-run baseline's completed-only interval mean of 6.906 differs from total observed time divided by attempts, 96.97, because unfinished intervals contribute most observed time. Use duration-weighted utilization over all observed time, including censored intervals.

Task-operation counts include only changes applied at successful full recomputations, excluding initialization and ordinary arrival/departure operations. Count starts and stops separately. The variant's long observation averages 115.80 such operations per recomputation.

Static exact-match percentages against DRF count user allocations; they do not measure unused resources. The earlier approximately 60% task-count agreement cannot be interpreted as 40% unused capacity.

The matched pilot observes similar pooled utilization to fresh PDRF, with 99.911% fewer full recomputations and 51.423% fewer total post-initialization task operations. Paired utilization differences change sign across trajectories; this is preliminary evidence under one demand/capacity regime, not a general superiority claim. Historical long-run averages above use different horizons and remain separate observations.

The one-resource [continuous weighted-fairness screen](continuous-weighted-pilot/README.md) implements Section 4 Algorithm A with equal weights and no integer rounding for the competitor. Its four exogenous streams are each reused across eight random threshold choices. Results are a separate one-resource comparison and should not be merged with the two-resource averages above. It supports leaving a discrete adaptation aside at this screening stage.

## Files and reproducibility

Each report links its scripts, source parameters, summaries, and figures. Original baseline and static CSVs are retained directly. The departure-trigger pilot stores attempts, intervals, and the first 10,000 event rows in `results/raw_outputs.zip`; hashes are recorded in its summary. The event-index figure uses every post-event observation, without window averaging; the older baseline figure explicitly uses interval averages and binned replay integrals.

The parameterized analytical model now includes both triggers. The saved historical scripts retain their original policy definitions. Focused equation checks can be run with `python analysis/validate_departure_equations.py`.

The trigger engine depends on the retained engine in `failure-time-extension/run_dynamic.py`. The separate engines preserve the implementations used for the recorded experiments. Retain the sibling directory layout when reproducing.

From the repository root, these focused checks do not rerun the long experiments:

```sh
python experiments/capacity-buffer-pilot/validate.py
python experiments/low-buffer-recomputation-pilot/validate.py
python experiments/utilization-trigger-pilot/validate.py
python experiments/utilization-trigger-pilot/compare_prefix.py --output /tmp/dpdrf-paired-first-100.json
```

Compare that final JSON numerically with [the recorded matched prefix](utilization-trigger-pilot/results/paired_first_100.json). Python 3.12.14 was used; plotting dependencies are in [requirements-plots.txt](../requirements-plots.txt). Individual reports give simulation commands. Select a separate output directory for reruns, rather than overwriting the recorded results. Wall limits control execution time, not a reproducible simulated horizon; the trigger report also gives its exact event-count stopping option.

