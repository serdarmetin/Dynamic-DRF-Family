# DPDRF checkpoint — 25 November 2026

**Later update:** the [six-level reserve refinement](../experiments/incremental-drf-pilot/reserve-refinement-results/README.md) is complete. Present **reserve as a use-case-dependent parameter**, retain the cutoff arrival rule and 10% departure trigger, and pause further buffer-size exploration. The earlier 4% suggestion is illustrative, not an agreed default. Its utilization is 93.45% / 85.51%; reducing reserve to 2.5% adds about one point per resource but increases measured CPU by 46% and full recomputations by 62%. Controller CPU, starts, and stops are regressed separately; execution costs remain parameters and must not be added across incompatible cost measures. The priority now is positioning the fairness/utilization tradeoff in suitable use cases.

The subsequent fairness discussion also distinguishes equally weighted user distributions of accumulated dominant-share service from the historical duration-weighted session-average plots. A roughly 70% accumulated-service crossover was found for the historical nearest-arrival 7.5% variant; it must not be transferred to the current cutoff variant without postprocessing its own data.

This checkpoint saves completed numerical work and the agreed policy decisions. The [model document](../DPDRF-model.md#4-research-status-and-remaining-work) holds the research roadmap. No new workload experiment is started by this update.

## Setting and comparison

Users declare fixed integer Leontief demand vectors, with no explicit maximum task count. Each allocated task continuously consumes its declared resources. Tasks retain resources until user departure or a full redistribution; individual task completions are not separate releases. Allocation and binding are instantaneous in simulated time. These are modeled consumption results, not physical hardware measurements.

For fixed capacities, let ds_i be the per-task dominant share, ds* its current maximum, and S_r = sum_i (ds*/ds_i)d_ir. Plain PDRF computes k = min_r R_r/S_r, h = k ds*, then g_i = floor(h/ds_i). Do not floor k before scaling. Successful full allocation requires k >= 1. Observation ends at the first full attempt failing that guarantee; failure of this sufficient condition is not proof that every possible positive-service allocation is infeasible.

Plain DPDRF retains h between distributions. A newcomer receives floor(h/ds_i) if positive and feasible; otherwise a full allocation is attempted. Departures release resources. A nonempty system recomputes after a departure when usage on every referenced resource is strictly below 90% of its actual post-last-full-allocation usage. Full updates apply net differences, allowing unchanged task allocations to continue.

The direct benchmark is **non-preemptive incremental DRF with skipping**. It starts at zero allocations on the same initial user set, repeatedly chooses the smallest current g_i ds_i, assigns one task if feasible, skips non-fitting users, and continues until none can receive a task. It retains incumbent allocations. Arrivals enter at zero; departures release all their resources and the assignment loop resumes. Waiting users remain eligible until their externally determined departure. The continuously ready loop is drained after each state change; this is not a periodic full DRF recomputation. Equal shares are ordered by user ID.

This is a direct DRF adaptation, not a reproduction of the complete Volcano scheduler. The [pinned Volcano implementation audit](volcano-derived-model.md) is retained as background. The earlier fresh-static-PDRF-at-every-event comparison remains diagnostic, rather than the main benchmark.

## Current experimental extension

The selected family is **extended DPDRF with a reserve and cutoff-based arrivals**:

1. Compute the full plain-PDRF allocation and retain its unrounded h. Make exactly one pass in ascending **base allocated dominant share** g_i ds_i, with ID ties. Give each user at most one extra task, provided it fits and leaves the selected reserve fraction of every total resource.
2. Save c as the **pre-extra** dominant share of the last user actually granted an extra task. If no extra task was granted, disable newcomer extras until the next full allocation. The post-extra share is not the cutoff.
3. For a newcomer, compute g = floor(h/ds_i). If zero or infeasible, attempt a full extended allocation. If the base allocation fits and g ds_i <= c, give one extra task if physically feasible. If only the extra task fails, retain the base allocation without triggering a full recomputation.
4. Arrivals may consume the reserved capacity. The reserve restricts full-allocation extension extras; it does not reduce the base PDRF allocation. A base allocation leaving less than the requested reserve is retained and recorded as an exception, rather than silently modified.
5. Keep the existing 10% departure trigger. Reset its usage references to the actual post-extension usage after every successful full allocation.

The earlier nearest-integer newcomer rule is superseded. The unreserved extended variant is dropped as a future candidate because of its observed recomputation cost; its results are retained as historical evidence. At the initial three-level checkpoint no final reserve was selected; the later six-level refinement presents separate regressions and leaves the value dependent on use case. The original plain-PDRF analytical identities and bounds do not automatically become theorems about these extra-task rules.

## Completed pilots

All direct comparisons reuse four independent traces of 100 simulated time units, with 200 initial users, Poisson arrival rate 200, exponential per-user departure hazard 1, and initial k_0 = 1.999. The time unit is the mean session duration, not an asserted second. Two resources use the original calibrated capacities and demand generator. Newcomers are not filtered to have ds_i below the current maximum. The runs contain 160,359 external events and 80,188 completed sessions, plus 783 sessions censored at the horizon. No DPDRF service-guarantee failure occurs. These are four traces at one demand/capacity regime, not independent demand-set replications or a complete lifetime estimate.

| Measurement | Plain DPDRF | Extended, 5% reserve | Extended, 7.5% reserve | Extended, 10% reserve | Incremental DRF |
|---|---:|---:|---:|---:|---:|
| Resource 1 utilization | 85.92% | 92.99% | 91.48% | 90.61% | 99.50% |
| Resource 2 utilization | 79.31% | 85.13% | 83.76% | 83.12% | 98.37% |
| Full recomputations, excluding initialization | 142 | 785 | 470 | 384 | None |
| Minimum session-average dominant share | 0.2741% | 0.3942% | 0.3883% | 0.3649% | 0% |
| Duration-weighted 1st percentile of session-average share | 0.3900% | 0.4687% | 0.4571% | 0.4468% | 0.2830% |
| Duration-weighted mean session-average share | 0.5510% | 0.5947% | 0.5850% | 0.5798% | 0.7172% |
| Completed users departing unserved | 0 | 0 | 0 | 0 | 658 |
| Incumbent task starts + stops at full updates | 16,155 | 40,745 | 31,790 | 31,391 | None |
| Controller CPU relative to plain control, reserve-search execution | 1.00 | 2.65 | 1.90 | 1.70 | Not comparable |

The DRF results are from the earlier matched baseline on identical event traces; DRF was not retimed in the reserve search. Only the DPDRF CPU columns share the reserve-search instrumentation. The 10% reserve had two base-allocation reserve exceptions; the other two reserve settings had none.

Resource utilization is accumulated usage divided by capacity and total observed time. On these identical complete horizons, integrated usage and the percentages have the same ordering. For user i, total dominant-share service is J_i = integral g_i(t)ds_i dt, and the session-average share is J_i divided by residence duration. Waiting contributes zero. Reported minima are actual individual minima over completed sessions; means and quantiles use residence-duration weights. A duration-weighted quantile is a distributional statistic, not a substitute for the minimum.

Incremental DRF's ordinary absolute mean first-service waiting time among served completed users is **0.00822 mean-session-duration units**, including immediate service. Among positive waits it is 0.00832, with a 95th percentile of 0.02505. The 658 users departing unserved are reported separately and are not assigned a finite time to first service. All are shorter than 0.1 mean session durations; DPDRF also has higher observed minima when restricting to sessions of at least 0.1, 0.5, or 1 unit. DPDRF has no intentional waiting under instantaneous computation; real controller/binding latency is not measured.

The [initial extended pilot](../experiments/incremental-drf-pilot/extended-results/README.md) used nearest arrivals. Without a reserve it attained 95.25% / 87.24% utilization but made 8,151 full recomputations, versus 142 for plain DPDRF. Its 7.5% reserved version made 411. Those are historical combined-rule comparisons, not interchangeable with the later cutoff search.

## What the buffer audit establishes

Postprocessing the plain-DPDRF traces separates target demand-mix slack, final-task rounding, and subsequent event flows:

| Duration-weighted fraction of total capacity | Resource 1 | Resource 2 |
|---|---:|---:|
| Residual immediately after the last full allocation | 14.178% | 22.927% |
| Unrounded-target slack from demand mix | 0.030% | 10.867% |
| Final-task rounding loss | 14.148% | 12.060% |
| Net subsequent departures minus arrival allocations | -0.102 percentage points | -2.241 percentage points |
| Actual rolling residual | 14.076% | 20.685% |

Thus much of the observed buffer originates at recomputation. A tighter departure trigger alone does not remove this reset residual. Existing logs do not establish the performance of a different trigger. The empirical buffer estimator uses fixed-window peak net inflows from these saved traces; it conditions on the old policy and provides a sizing starting point, not a reserve guarantee or a policy-independent optimum.

## Interpretation and checkpoint decisions

The extension improves utilization relative to plain DPDRF while preserving stronger observed lower-end service than the non-preemptive DRF comparator. Incremental DRF still delivers more aggregate service and higher utilization in this workload, with short ordinary waits. The objective is a useful utilization/fairness/cost tradeoff, not eliminating the utilization gap. The 5% reserve is the highest-utilization tested candidate; 7.5% offers a less costly compromise. Three tested points do not identify an optimum.

No computational advantage over incremental DRF is established. Heap selection may be logarithmic, while the number of assignments and feasibility checks also matters; the current skip implementation scans blocked users and is not an optimized complexity benchmark. Earlier CPU diagnostics have unequal observer instrumentation and must not be compared. The matched DPDRF-variant timings are single-execution Python diagnostics, not replicated production measurements.

DPDRF periodically readjusts incumbent shares; non-preemptive incremental DRF can leave a long-lived incumbent holding an allocation obtained under a lighter population. Neither rule compensates users for historical service. A DRF scheme with memory could target a different temporal criterion, but its recomputation and compensation policy must be specified and costed. The present empirical service distribution is not a proof of temporal max-min optimality. Likewise, discrete progressive-filling structure does not imply exact instantaneous DRF equality or monotone filling across redistributions.

The two agreed next investigations are **heterogeneous residence times** and **interruptive/reallocating DRF**, initially kept separate. Neither has been run. Preserve the current departure trigger and obtain explicit user confirmation before starting any new numerical experiment. Academic comparisons use matched assumptions; industry statistics remain a separate market-context track.

## Retained evidence

- [Original incremental-DRF comparison and buffer audit](../experiments/incremental-drf-pilot/README.md).
- [Empirical buffer estimator](../experiments/incremental-drf-pilot/buffer-estimate.md).
- [Historical extended/nearest pilot](../experiments/incremental-drf-pilot/extended-results/README.md), including the demand-share fairness figure.
- [Current cutoff reserve search](../experiments/incremental-drf-pilot/reserve-search-results/README.md).
- [Raw archive assembly instructions](../experiments/incremental-drf-pilot/README.md#raw-archives); all raw users, events, and full-allocation logs are retained in verified split archives.

Saved validation reports cover scan-versus-heap DRF, independent service integration, full-extension and rounding boundaries, cutoff ties, non-fitting extras, absent cutoffs, historical controls, identical observation windows, and service conservation. Reproduction commands are recorded in the individual reports. No new simulation is needed to inspect this checkpoint.
