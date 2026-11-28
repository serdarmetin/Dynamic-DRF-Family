# Manuscript review and integration status

Updated 28 November 2026. The author-edited draft is the basis for the next manuscript version. The repository's existing LaTeX, PDF, source ZIP, and data provenance describe the earlier 27 November snapshot.

## Accepted narrative and analytical core

The author has reviewed the abstract, introduction, system model, plain DPDRF mechanism, extension, discussion, and conclusion. The arrival–departure chapter previously referred to as Chapter 4 is also accepted, including the portions previously left for detailed review.

Do not continue to list that chapter as pending approval. The [current model](../DPDRF-model.md) and [detailed analysis](../docs/plain-policy-analysis.md) carry the accepted concepts into the repository.

The narrative defines users, tasks, sessions, dominant shares and service before using them; explains dynamic DRF's retention/readjustment choices; introduces plain buffering; and then adds the reserve-controlled extension.

## Numerical evaluation: correction and redesign pending

- Remove the departure-induced utilisation-drop full reset from DRF. Keep the DPDRF trigger.
- Review timing coverage and recalibrate the corrected implementation before comparative runs.
- Separate arrival-rate and mean-session-duration series. The previous common rescaling did not isolate duration effects.
- Remove the one-minute setting from the revised experiments and manuscript.
- Agree capacity treatment, workload ranges, initialisation, horizons, repetitions, and computational budget.
- Retain old reports and raw data as historical records, not replacement corrected evidence.
- Revisit numerical claims, figures and captions after the approved corrected measurements.

No completed whole-study reset-trigger audit is claimed. No experiment, replay, or timing benchmark is authorised without explicit confirmation.

## Related work

The related-work section remains to be developed through primary-source review with the author. The placeholder is intentional.

## Source integration after author upload

Preserve the author's actual text and minor corrections. Do not overwrite it from the earlier repository snapshot.

- Create a separate related-work section file.
- Separate discussion and conclusion.
- Update the main input order.
- Fix pseudocode placement, including the DRF heap procedure.
- Align appendix notation with the reviewed chapter: total capacities R_r, event rate nu(S), and arrival-block probability based on rho.
- Check definitions, labels, cross-references, tables, figures and bibliography.
- Rebuild the source/PDF bundle only after the merge and evidence updates.

The previous line-number review list has been removed because it referred to the superseded snapshot.

## Release criterion

Produce a clean, checked work before preprint submission. Oxford or Berkeley application timing does not determine the release date. Applications can describe a manuscript in preparation, with a provisional anticipated date if the author chooses.

The [roadmap](../ROADMAP.md) is the sole active work plan. Repository visibility and submission status are unchanged.
