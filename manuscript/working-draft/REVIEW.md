# Manuscript review and integration status

Updated 28 November 2026. The author's uploaded draft is now the working source. The earlier repository version is archived as the AI-generated initial draft. Numerical data and assets remain historical snapshots pending corrected experiments.

## Narrative and analytical core

The author has reviewed the abstract, introduction, system model, plain DPDRF mechanism, extension, discussion, and conclusion.

The [current model](../../DPDRF-model.md) and [detailed analysis](../../docs/plain-policy-analysis.md) carry the manuscript's model and concepts into the repository.

The narrative defines users, tasks, sessions, dominant shares and service before using them; explains dynamic DRF's retention/readjustment choices; introduces plain buffering; and then adds the reserve-controlled extension.

## Numerical evaluation: correction and redesign pending

- Code correction completed: DRF no longer uses the departure-drop reset. Keep the DPDRF trigger. The new C engine matches corrected Python on 140 deterministic comparisons. Manuscript experimental text still needs revision.
- Review timing coverage and calibrate native C before comparative runs; no C performance measurements have been made.
- Separate arrival-rate and mean-session-duration series. The previous common rescaling did not isolate duration effects.
- Remove the one-minute setting from the revised experiments and manuscript.
- Agree capacity treatment, workload ranges, initialisation, horizons, repetitions, and computational budget.
- Retain old reports and raw data as historical records, not replacement corrected evidence.
- Revisit numerical claims, figures and captions after the approved corrected measurements.

No completed whole-study reset-trigger audit is claimed. No experiment, replay, or timing benchmark is authorised without explicit confirmation.

## Related work

The related-work section remains to be developed through primary-source review with the author. The placeholder is intentional.

## Source integration completed

- Imported the author's uploaded source without changing its prose or equations.
- Extracted related work into `02-related-work.tex` and conclusion into `09-conclusion.tex`.
- Renumbered the main section files and updated `main.tex`.
- Collected the AI acknowledgement, references and appendices in `10-back-matter.tex`.
- Kept the DRF heap pseudocode within its policy subsection and restored indentation.
- Compiled the reorganised source and checked references and content preservation.
- Archived the earlier source, PDF, and bundle under `ai-generated-initial-draft/`.

Still pending: align appendix notation with the arrival–departure chapter (total capacities R_r, event rate nu(S), and arrival-block probability based on rho); revise experimental text and assets after corrected measurements; complete related work. These scientific edits were not folded into the structural import.

The previous line-number review list referred to the superseded initial draft.

## Release criterion

Produce a clean, checked work before preprint submission. Oxford or Berkeley application timing does not determine the release date. Applications can describe a manuscript in preparation, with a provisional anticipated date if the author chooses.

The [roadmap](../../docs/archive/ROADMAP.md) records the work plan at that stage. Repository visibility and submission status are unchanged.


