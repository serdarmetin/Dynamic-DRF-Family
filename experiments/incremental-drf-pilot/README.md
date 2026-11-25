# Incremental DRF with skipping: matched service pilot

25 November 2026. **Historical plain-PDRF comparison**; subsequent extended and cutoff-arrival results are linked below. This is the first comparison of the agreed incremental DRF policy with the existing DPDRF policy. It is not a reproduction of the complete Volcano scheduler.

## Question and policy definitions

Compare per-user time-averaged dominant-share service, especially the least-served user, alongside resource utilisation. Define q_i(t) = g_i(t) ds_i, J_i = integral q_i(t) dt over the user's observed residence, and average q_i = J_i / observed duration. Waiting counts as residence with zero service. Per-user dominant shares are always calculated against fixed total capacities, not remaining capacity.

Incremental DRF initializes by allocating from zero. It retains incumbent tasks and continually selects the user with the smallest current g_i ds_i, breaking ties by user ID (arrival order, including deterministic initial IDs). It assigns one task if feasible, updates its share and repeats. It skips infeasible users and stops assigning only when no user's next task fits. Newcomers enter at zero; departures release their full allocation. No preemption and no full redistribution occur. All users remain eligible until their externally determined departure, including users waiting without a first task. Individual tasks retain resources throughout residence; there are no additional task-completion releases.

The simulation drains every feasible assignment after each state change. Because allocation computation is instantaneous in the simulated clock and the state is otherwise unchanged, this represents the continuously ready allocation loop; it introduces no periodic scheduling interval or event grouping. The heap compares integer-scaled dominant shares exactly; resource feasibility uses integer demands and exact capacity floors.

DPDRF uses the unchanged exact Fraction kernel and existing retained-target arrival rule, with the 10% departure-utilisation trigger. No heuristic or anticipatory trigger is included. Its previous allocations are updated by net task differences. The two policies initialize independently by their own algorithms on the identical initial demand set.

## Workload

- Four independent 100-unit trajectories; mean session duration one unit; Poisson arrival rate 200 per unit; exponential departure hazard one per user per unit. Simulated units are not asserted to be seconds.
- Same initial 200 demand vectors and exact calibrated capacity ratio as the earlier capacity-buffer pilot, using k_0 = 1.999.
- The unchanged demand generator uses its reference grid and normal-shaped magnitude law (reference mu 0.5, sigma 0.15), one randomly chosen dominant coordinate and a smaller other coordinate. These reference parameters are not a claim about the actual ds distribution after capacity calibration.
- Newcomer demands are not filtered to be below the current or initial maximum dominant share.
- Exactly the same 160,359 external events as the earlier four-run matched PDRF pilot. Event hashes and historical DPDRF utilisation/recomputation counts agree in all four runs.
- No DPDRF service-guarantee failure occurred. The runs stop at their fixed horizon; failure lifetimes remain censored. If failure occurs in a rerun, the script stops both policies at that common time.

## Results

Resource utilisation is weighted by observation time. Average service and service-distribution quantiles are weighted by user residence duration, never by an unweighted mean of user averages. The minimum is the actual minimum user average, without a quantile replacement.

| Measurement | DPDRF | Incremental DRF, skip |
| --- | ---: | ---: |
| Resource 1 time-average utilisation | 85.924% | 99.504% |
| Resource 2 time-average utilisation | 79.315% | 98.374% |
| Minimum session-average dominant share, completed sessions | 0.2741% | 0% |
| Duration-weighted 1st percentile of session-average share | 0.3900% | 0.2830% |
| Duration-weighted 5th percentile | 0.4367% | 0.3758% |
| Duration-weighted 10th percentile | 0.4599% | 0.4176% |
| Duration-weighted median | 0.5544% | 0.5594% |
| Duration-weighted 90th percentile | 0.6338% | 0.9379% |
| Duration-weighted 99th percentile | 0.6983% | 4.1688% |
| Duration-weighted mean share, completed sessions | 0.5510% | 0.7172% |
| Completed users receiving no service | 0 / 80,188 | 658 / 80,188 (0.821%) |
| Fraction of completed user residence time with zero service | 0% | 0.829% |

The mean and aggregate dominant-share service favour incremental DRF; DPDRF improves the observed minimum and lower service quantiles. This is a distributional tradeoff, not a finding that DPDRF delivers more total service or a proof of universal temporal max-min fairness.

Across matched completed sessions, DPDRF's average share is higher for users accounting for 55.70% of residence time. The per-user raw results retain the complete distributions and paired differences rather than asserting that all users benefit. Arrival/departure competition differs across users; the matched traces hold that competition fixed across policies.

## Is the zero minimum driven only by very short sessions?

All 658 unserved completed users are post-initial arrivals with residence shorter than 0.1 mean session durations. This is important context for the minimum. DPDRF nevertheless has a larger minimum when these short sessions are excluded:

| Minimum residence, in mean-duration units | Matched completed arrivals | DPDRF minimum average share | Incremental DRF minimum average share |
| --- | ---: | ---: | ---: |
| 0 | 79,388 | 0.2741% | 0% |
| 0.1 | 71,734 | 0.2741% | 0.04279% |
| 0.5 | 47,906 | 0.2839% | 0.1673% |
| 1 | 29,043 | 0.2854% | 0.2200% |

These are sensitivity descriptions of this pilot, not additional independent experiments. The minimum is higher for DPDRF in each of the four trajectories separately, and not only after pooling.

## Censoring and aggregation

There are 80,971 observed users across all runs: 80,188 completed and 783 still active at cutoff. Initial users are treated as starting at time zero, not as a reconstruction of unobserved prehistory. The main session-distribution table uses completed sessions; sensitivity excludes the 800 simultaneous initial users as well. Results for all partially observed users are reported separately in summary.json. No user's observed partial session is labelled a completed lifetime.

For all observed users, total J is 442.1618 under DPDRF and 575.9293 under incremental DRF. Total common residence is 80,260.7505. Resource-time utilisation uses total observation time 400. The sum of users' integrated shares is checked against an independent aggregate-share time integral in each policy/run. Dominant-share service is distinct from utilisation of either individual resource.

DPDRF made 142 full recomputations, removing 8,578 incumbent task units during those recomputations. Incremental DRF has no incumbent removals except external departures, by definition. The latter's waiting/service disadvantage must therefore be interpreted alongside its lack of eviction. It is not a comparison against every preemptive DRF adaptation.

## Validation and limits

`validate.py` compares the heap algorithm with an independent scan oracle using Fraction dominant shares, for 2,000 random state changes. It also compares lazy service tracking against direct integration for 1,002 users. Capacity assertions, paired observation windows, service conservation and four historical trace/result matches pass.

The CSV/JSON timing values are diagnostics, not a fair computational-cost comparison: incremental timing includes its service-tracking calls while the retained DPDRF engine times its policy without the external service observer. Do not compare these CPU values. Balanced instrumentation and compiled implementation benchmarks remain separate work.

This is one fixed capacity/demand-distribution regime and four workload seeds. It establishes an initial measurable contrast; it does not establish robustness across capacity, demand spread, arrival load or session laws. Full ordered max-min comparisons and uncertainty estimates are not claimed here.

## Files and reproduction

```bash
python experiments/incremental-drf-pilot/run_comparison.py --output experiments/incremental-drf-pilot/results --runs 4
python experiments/incremental-drf-pilot/validate.py
python experiments/incremental-drf-pilot/plot_results.py
```

- `results/summary.json`: per-run and duration-weighted pooled results.
- `results/validation.json`: independent oracle checks and duration sensitivity.
- `results/users.csv`: both algorithms' service histories summarized per user, including first service, residence, integrated service and completion status.
- `results/paired_users.csv`: matched per-user differences.
- `results/events.csv.gz`: every external event and post-event utilisation/waiting state.
- `results/service_and_utilization.png`: duration-weighted service quantiles (axes exchanged at the user's request) and individual-event utilisation for the first 5,000 run-0 events.
- `results/raw_outputs.zip`: compressed copy of raw CSVs and event log.

The unchanged helper files in matched-pdrf-pilot and failure-time-extension, and the saved capacity-buffer-pilot inputs, are dependencies.

## Residual-capacity audit of existing traces

`audit_buffer.py` reads saved event, attempt and interval logs. It generates no events and executes no allocation policy. It uses the active demand vectors at saved distribution times to algebraically separate unrounded-target slack from rounding loss. The last distribution's residual is duration-weighted over its subsequent observed interval; this is an accounting reference, not unused capacity that remains unchanged in reality.

| Fraction of total capacity, time-weighted | Resource 1 | Resource 2 |
| --- | ---: | ---: |
| Residual after the last full allocation | 14.178% | 22.927% |
| Of which: slack at the unrounded target due to demand mix | 0.030% | 10.867% |
| Of which: loss from final task-count floors | 14.148% | 12.060% |
| Net subsequent change: departures minus arrival allocations | -0.102 percentage points | -2.241 percentage points |
| Actual rolling residual | 14.076% | 20.685% |

The positive part of net accumulation above each interval's starting residual averages 2.178 and 1.268 percentage points, respectively. Net depletion below that starting residual averages 2.280 and 3.509 percentage points. These are separate time-integrated positive and negative excursions, not attribution of every byte to a particular arrival or departure.

Most observed residual therefore originates at the full distributions. Tightening the departure trigger targets a smaller additional accumulation component; these logs do not predict the counterfactual recomputation frequency or utilisation under another threshold. Resource 2's demand-mix slack must not be called rounding loss or exclusively departure-induced slack.

Detailed values and snapshot decomposition are in `results/buffer_audit.json` and `results/buffer_snapshots.json`. Reproduce using `python experiments/incremental-drf-pilot/audit_buffer.py`. This audit and the axis change were postprocessing only. Subsequently authorized extended-PDRF and cutoff-reserve pilots are recorded separately below; the departure trigger remains unchanged.


## Subsequent work and current selection

- [Empirical buffer estimate](buffer-estimate.md): fixed-window net inflow statistics from saved ordinary-DPDRF traces; conditional estimates, not a policy-independent guarantee.
- [Initial extended comparison](extended-results/README.md): historical nearest-rounded arrivals; includes the unreserved variant that was subsequently dropped.
- [Cutoff reserve search](reserve-search-results/README.md): current 5%, 7.5%, and 10% candidates using the pre-extra share of the last granted extra task. Nearest rounding is superseded; no final reserve is selected.
- [Consolidated checkpoint](../../docs/checkpoint-2026-11-25.md): absolute waiting-time convention, comparative findings, and agreed next directions.

## Raw archives

Raw CSV/event files listed above and in the later reports are retained inside split ZIP archives, rather than duplicated as large unpacked files. Reassemble, verify, and extract before running raw-data validation or plotting. From the repository root:

```bash
python experiments/incremental-drf-pilot/assemble_raw.py --results experiments/incremental-drf-pilot/results
python -m zipfile -e experiments/incremental-drf-pilot/results/raw_outputs.zip experiments/incremental-drf-pilot/results
```

Repeat with `extended-results` and `reserve-search-results` in place of `results`. Each directory's `raw_archive_manifest.json` records archive and part sizes and SHA-256 hashes. The helper verifies all parts and the joined archive. Existing `raw_manifest.json` files retain the original output hashes. The full simulation scripts regenerate the raw outputs, but should only be run after explicit confirmation. The assembly, extraction, and validation steps do not launch the recorded workload experiments.


## Reserve tradeoff and use-case-dependent choice

The [subsequent six-level refinement](reserve-refinement-results/README.md) presents regression plots and retains **reserve as a use-case-dependent parameter**. The 4% suggestion is illustrative, not an agreed default. Keep the cutoff arrival rule and 10% departure trigger. Further reserve experiments are paused; controller CPU, starts, and stops remain separate until a runtime/hardware context supplies comparable cost weights. Historical nearest-arrival and three-level results above retain their original definitions. The later fairness discussion uses equally weighted user distributions of accumulated service; this is distinct from the duration-weighted session-average distributions in the original plots.
