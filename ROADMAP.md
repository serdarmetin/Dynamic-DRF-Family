# DPDRF roadmap

Updated 29 November 2026. This is the sole active roadmap. Dated reports and checkpoints record development history rather than additional work plans.

## Objective and argument

Develop a coherent study of dynamic multi-resource allocation: define the service problem, show how retaining and readjusting allocations produce different outcomes, introduce plain DPDRF, and then use the extension's reserve parameter to control the utilisation–recomputation trade-off. The evaluation must identify the operating conditions under which the differences matter.

The comparison covers utilisation, lower-end accumulated service and session-average share, admission response, scheduling computation, and separate task starts/stops. It does not select conditions solely to favour one algorithm.

## Model and manuscript foundations

- The revised abstract and introduction establish the narrative and define concepts before use.
- The system model specifies fixed integer per-task Leontief demands, no declared maximum task counts, externally determined sessions, and continuous consumption of declared resources.
- Plain DPDRF retains the unrounded level h, admits positive fitting proposals, uses its own relative departure-drop trigger, and applies net task-count changes.
- The arrival–departure analysis contains the interval, lifetime, and observation-horizon derivations.
- The one-pass extension uses a reserve parameter and retains the last successful extra assignment's pre-extra allocated dominant share as the newcomer threshold.
- Zero reserve is a boundary setting of the extension. Plain DPDRF remains the simpler option without that pass.
- Discussion and conclusion frame the result as a measured trade-off. Multi-agent AI remains a potential application for discussion.

Related work is still outstanding. Numerical interpretation and final claims must be revisited after correcting the comparator and redesigning the experiments.

## 1. Consolidate the repository — current documentation checkpoint

Carry the manuscript narrative into the problem definition and preliminaries. Separate current specification, analytical model, implementation defects, historical measurements, and future experiments.

The current entry points are:

- [Model and preliminaries](DPDRF-model.md).
- [Software design](implementations/code-documentation/README.md).
- [Plain-policy analysis](docs/plain-policy-analysis.md).
- [Experiment index](experiments/README.md).
- [Manuscript review status](manuscript/working-draft/REVIEW.md).

The previous model document is retained as a [dated archive](docs/archive/model-checkpoint-2026-11-27.md). Do not treat its experiment plan or publication targets as current instructions.

## 2. C implementation completed; timing review and calibration pending

Before new comparative measurements:

1. Completed: remove the utilisation-drop full reset from DRF; retain it for DPDRF. Both corrected Python and C implement this distinction.
2. Preserve DRF's heap ordering by allocated dominant share and user ID, one-task assignments, blocked-user reconsideration after releases, and retention of existing shares.
3. For resetting DRF, retain the agreed arrival-insufficiency reset outside an ongoing fill. Arrivals during filling join without restarting it.
4. Review which real operations the timing calibration covers: arrival/departure handling, heap operations, failed-fit checks, reset preparation, and full allocation. Calibrated time must correspond to the corrected implementation.
5. C now records arrival/departure reset causes, attempts, completions, assignment steps, starts and stops. Review counter coverage in the final measurement pipeline.
6. Completed for policy/event correctness: 140 deterministic comparisons of C against corrected Python, including event states, service and operation counts. Timing measurement paths still need review.

Absence of an observed trigger would not alone certify a fair runtime comparison. The previous replay audit was interrupted and is not a completed audit of the whole study. It is not a substitute for corrected measurements.

The [C implementation](implementations/simulated%20timing/c/README.md) and the Python DRF correction are complete, with strict compilation and deterministic correctness checks. AddressSanitizer and UndefinedBehaviorSanitizer passed; LeakSanitizer could not run under this environment's process tracing. No workload replay, timing benchmark or new comparative experiment has been run.

Keep Python workload generation, analysis and plotting. Use the C policies and shared event engine for the revised measurements after agreeing native C calibration scope. Historical Python calibration values must not be labelled C measurements. Timing benchmarks and experiments still require explicit confirmation.

## 3. Agree the independent experiment series

Replace the former common rescaling of arrivals and sessions with separate controlled series:

| Series | Vary | Hold fixed |
|---|---|---|
| Session duration | Mean session duration | Arrival rate and the chosen duration-law shape |
| Arrival intensity | Arrival rate | Session-duration distribution |
| Demand spread | Demand-generation spread | Chosen temporal parameters |
| Capacity/task scale | Capacity scale | Demands and event traces |
| Duration heterogeneity | Duration spread/type mixture at a fixed overall mean | Arrival rate and independent demand law |

The one-minute common-time-scaling condition is removed altogether from the revised experiment design and paper. Old files remain archived.

Choose temporal ranges against **measured algorithm execution times**, including full DRF filling and full DPDRF recomputation as well as direct admission. Do not determine relevance from a heap operation or an admission microbenchmark alone. Keep a common timing basis across algorithms.

Before approving runs, settle:

- Capacity treatment as expected population changes. With Poisson arrivals and independent exogenous sessions, expected population is lambda times mean session duration; fixing arrival rate while varying duration changes population and resource pressure.
- Initial population and allocation state for each condition, including how startup is separated from later operation.
- Physical-time units, observation horizon, warmup where justified, repetitions, and stopping/censoring rules.
- Which demand spreads, capacity levels, and reserve settings are necessary for a reviewable design.
- Calibration platform, arithmetic representation, measurement coverage, and the run-time budget.

There is no independently prescribed aggregate departure stream: each user's sampled session duration determines departure. Conditional aggregate departure intensity follows from the population and duration law.

The retained reserve choices are beta = 0 and beta = 0.075 unless explicitly revised. The latter is a representative pilot choice, not an established optimum. Baseline k0 = 1.5 and capacity multipliers from the previous study are historical starting points for protocol discussion, not an automatic new sweep.

## 4. Run only the approved corrected experiments

After confirmation of the protocol and computational budget:

- Use the same workload trace across policies within each comparison.
- Distinguish independent workload repetitions from evaluations on a shared trace.
- Save source revisions, parameters, calibration, traces, trigger causes, raw per-user service, operation counts, failures, and incomplete observations.
- Record arrivals and departures that occur while the scheduler computes.
- Preserve total-capacity utilisation, actual residuals, and buffer-served admissions.
- Keep scheduler computation separate from task execution changes.
- Label corrected outputs separately from historical reports; do not silently overwrite or merge incompatible measurements.

**No workload experiments, replays, or timing benchmarks start without explicit user confirmation.** A request to inspect existing records is not permission to replay the workload.

## 5. Analyse and present the corrected results

Organise results around the five comparison criteria and their dependence on scheduling pressure. Keep session duration, arrival rate, expected population, and capacity pressure explicit.

Use compact grouped tables, representative service scatterplots, run-to-run variation, and a supporting gallery. Present accumulated service and session-average share separately. Waiting times are absolute; unserved and incomplete users are reported explicitly. Keep buffer-size regression as an adjustable trade-off rather than selecting a universal optimum.

Do not carry old numerical superiority claims into the revised paper until the corrected measurements support them.

## 6. Complete related work and revise the working manuscript

The author's uploaded source has been integrated as the working copy. Related work and conclusion now have separate files; section filenames and the main input order are renumbered; AI acknowledgement, references and appendices share one back-matter file. The DRF pseudocode stays in its policy subsection. The reorganised source compiles and preserves the uploaded manuscript's content. The earlier repository draft is archived as the AI-generated initial draft.

Remaining work:

- Review primary literature with the author and write related work.
- Align appendix notation with the arrival–departure chapter.
- Correct the experimental specification and replace numerical tables, captions, plots, and claims using approved corrected measurements.
- Recheck definitions, labels, references, bibliography, and source/PDF correspondence after substantive edits.

The structural import preserves the author's wording and corrections; it does not resolve the pending experimental redesign.

## 7. Final review and release

Prioritise a clean, checked article over Oxford or Berkeley application deadlines. Describe the work in applications as a manuscript in preparation; any anticipated preprint date is provisional.

Compile and review the merged manuscript, confirm reproducibility, and settle release metadata before submission. No publication date, repository-visibility change, application upload, or preprint submission is authorised by this roadmap.


