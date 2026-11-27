# Author review guide

The first draft is complete, with a compiled PDF, editable LaTeX and lightweight source data. Review one coherent component at a time; no new experiments are required simply to begin this review.

## Suggested order

1. **Narrative and model.** Start with Sections 1–3 (`01-introduction.tex`, `02-model.tex`, `03-plain.tex`). Confirm the intended progression, the explicit absence of maximum task demands, declared-resource consumption, resource-holding sessions, and the two precisely specified DRF adaptations.
2. **Algorithm.** Review Algorithm 1 and Algorithm 2 alongside the “Full precomputation,” “Event rules,” and “Arrival rule and the zero-reserve boundary” paragraphs. The full calculation retains unrounded k; extension ordering uses base allocated dominant shares. Zero reserve removes a protected target but need not eliminate residuals. Departure triggering uses a strict relative drop on every positive-reference resource.
3. **Mathematics.** Review Section 4 and Appendix A as a single derivation. The state includes the retained target and reference totals, failure means the PDRF service criterion k < 1, and expected visits replace a stationary-frequency postulate. The simple extended instantaneous envelope in Section 5 is stated separately from the plain-policy theory and finite-clock observations.
4. **Evidence.** Review Section 6, especially cohort definitions, timing assumptions, the distinction between accumulated service and session-average share, and the fact that the reserve pilot and main sweep have different original settings. Tables are generated from saved inputs. Durations and arrivals share a mean/population target in expectation, not exact sample balance.
5. **Claims and presentation.** Review the seniority interpretation and the discussion of task-change costs. Scheduler busy excludes execution-side switching, checkpointing and migration. Counts describe task units and are not equated with OS context switches. Two independent blocks support descriptive results; there is no latency significance test, universal fairness theorem, or production-runtime claim.
6. **Author decisions before external use.** Approve the title, AI-assistance acknowledgment, author details, document status, and release wording. Related-work coverage is a focused first pass with verified primary sources, not an exhaustive novelty search. Decide whether the development repository should become public alongside a preprint; its visibility has not been changed.

## Evidence used

- Original plain-DPDRF versus incremental-DRF pilot: four matched 100-unit traces, initial k = 1.999; the original service quantiles are duration-weighted and are not silently relabeled as equal-user quantiles.
- Six-level cutoff reserve pilot: matched utilization, full counts, policy CPU and incumbent task-change counters. Its plain control is available in the same instrumentation.
- Complete sweep: 216 trials, two independent blocks, three demand spreads, three capacities, zero and two finite timing mappings. DPDRF is shown at zero and 7.5% reserve.
- Duration pilot: 64 trials, 80/20 short/long exponential mixture with tenfold conditional mean ratio, fixed overall mean one, horizons 50 and warmup 10. The primary service cohort is completed arrivals at time 10 or later; censored long sessions remain identified.

## Draft status

The PDF compiles with resolved references and no overfull layout boxes. Input hashes and figure conditions are recorded in `provenance.json`. The derivations and empirical interpretations still require author approval before the manuscript is represented as finalized or submitted. No new simulations, submission, public release, or application upload were performed in preparing this draft.

## Source locations in this draft

Line numbers locate the current snapshot; paragraph and section names remain useful after edits.

| Passage | Source |
|---|---|
| Full allocation | [sections/03-plain.tex, line 4](sections/03-plain.tex#L4) |
| Event rules | [sections/03-plain.tex, line 28](sections/03-plain.tex#L28) |
| Stopped-process theorem | [sections/04-analysis.tex, line 61](sections/04-analysis.tex#L61) |
| Extension | [sections/05-extension.tex, line 6](sections/05-extension.tex#L6) |
| Cutoff arrival | [sections/05-extension.tex, line 16](sections/05-extension.tex#L16) |
| Timing assumptions | [sections/06-evaluation.tex, line 24](sections/06-evaluation.tex#L24) |
| Duration pilot | [sections/06-evaluation.tex, line 64](sections/06-evaluation.tex#L64) |
| Expected visits | [sections/08-appendix.tex, line 76](sections/08-appendix.tex#L76) |
