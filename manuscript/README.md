# DPDRF manuscript

**Repository source/PDF snapshot: 27 November 2026. Superseded in review by the author's edited draft.**

The author has since reviewed and revised the abstract, introduction, model, plain mechanism, arrival–departure analysis, extension, discussion, and conclusion. The arrival–departure chapter is accepted. The current specification is in [the model](../DPDRF-model.md), and [the roadmap](../ROADMAP.md) records the experimental correction and redesign. The source and compiled files linked below remain the earlier snapshot; they will be replaced by a checked merge of the author's source bundle when supplied.

- [Read the earlier compiled snapshot](DPDRF_manuscript.pdf).
- [Download the earlier editable source snapshot](DPDRF_source.zip).
- [Review and integration status](REVIEW.md).
- [Main LaTeX source](main.tex); section files are in `sections/`.

The narrative proceeds from the distributional drawbacks of the two dynamic DRF adaptations to plain DPDRF, residual capacity as an admission buffer, and a one-pass extension with a reserve parameter. Zero reserve is a boundary setting of the extension, not a fourth scheduling approach. Plain DPDRF remains available as the simpler, lower-computation alternative.

The earlier manuscript snapshot is self-contained: it includes the plain-policy analysis, pseudocode, matched numerical comparisons, one representative service scatterplot, reserve trade-off plots, and supplementary tables. The full experimental galleries remain in the repository rather than being reproduced wholesale in the paper. The duration-mixture evidence supports a seniority interpretation for non-resetting DRF without asserting a universal temporal max-min theorem.

## Build

Use Python with NumPy and Matplotlib, and a TeX Live distribution containing pdfLaTeX, BibTeX, AMS mathematics, graphicx, booktabs, multirow, float, listings, microtype, hyperref, enumitem and placeins:

    python build.py

Alternatively, compile `main.tex` with pdfLaTeX, run BibTeX, then compile twice more. The source package includes prebuilt figure PDFs and the bibliography output, so figures need not be regenerated to compile it. `build_assets.py` regenerates tables and figures from lightweight saved data; it never runs workload experiments.

`provenance.json` records input hashes and selected conditions. The data under `data/` are snapshots of the existing reports, not new measurements. Large raw traces and detailed galleries remain under `experiments/`.

The numerical comparisons in this snapshot used the earlier DRF implementation and included the now-removed one-minute setting. They await the correction and redesign specified in the roadmap. Preprint publication is not tied to application deadlines.

This is a working manuscript before preprint submission. Its current status is not an arXiv submission, journal submission, or peer-reviewed publication. Repository access remains unchanged. No affiliation, contact address, or venue has been assumed for the author.
