# DPDRF roadmap

**Historical roadmap, last updated 1 December 2026.** See the [manuscript submission source](../../manuscript/draft-04.12.2026/) and [experiment index](../../experiments/README.md) for the study and its completed evaluation.

See the [second-stage checkpoint](checkpoint-2026-12-01.md) for the completed changes and pilot observations.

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

- [Model and preliminaries](../../DPDRF-model.md).
- [Software design](../../implementations/code-documentation/README.md).
- [Plain-policy analysis](../plain-policy-analysis.md).
- [Experiment index](../../experiments/README.md).
- [Manuscript review status](../../manuscript/working-draft/REVIEW.md).

The previous model document is retained as a [dated archive](model-checkpoint-2026-11-27.md). Do not treat its experiment plan or publication targets as current instructions.

## 2. Review the measured execution implementation

The departure-induced reset was removed from DRF. The current C implementation uses a single thread and advances workload time using measured scheduler operation durations. The laptop pilot validated the per-user wait breakdown on a shared trace. See the second-stage checkpoint for the change from calibrated timing, the controller design and the replay comparison.

## 3. Run the current evaluation matrix

The [full runner](../../experiments/runs/FULL-TIMING.md) implements the main and session-duration matrices described in the working manuscript. Its two workload-to-physical-time mappings are part of the current design. Later sensitivity studies can vary arrival intensity and session duration independently to establish the range over which the observed utilisation crossover holds.

## 4. Run only the approved corrected experiments

After confirmation of the protocol and computational budget:

- Use the same workload trace across policies within each comparison.
- Distinguish independent workload repetitions from evaluations on a shared trace.
- Save source revisions, parameters, timing diagnostics, traces, trigger causes, raw per-user service, operation counts, failures, and incomplete observations.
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


