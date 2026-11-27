# DPDRF manuscript

**Complete first working draft, 27 November 2026. Author review is pending.**

- [Read the manuscript](DPDRF_manuscript.pdf).
- [Download the editable source package](DPDRF_source.zip).
- [Review notes](REVIEW.md): scope, evidence boundaries, and an order for author review.
- [Main LaTeX source](main.tex); section files are in `sections/`.

The narrative proceeds from the distributional drawbacks of the two dynamic DRF adaptations to plain DPDRF, residual capacity as an admission buffer, and a one-pass extension with a reserve parameter. Zero reserve is a boundary setting of the extension, not a fourth scheduling approach. Plain DPDRF remains available as the simpler, lower-computation alternative.

The manuscript is self-contained: it includes the plain-policy analysis, pseudocode, matched numerical comparisons, one representative service scatterplot, reserve trade-off plots, and supplementary tables. The full experimental galleries remain in the repository rather than being reproduced wholesale in the paper. The duration-mixture evidence supports a seniority interpretation for non-resetting DRF without asserting a universal temporal max-min theorem.

## Build

Use Python with NumPy and Matplotlib, and a TeX Live distribution containing pdfLaTeX, BibTeX, AMS mathematics, graphicx, booktabs, multirow, float, listings, microtype, hyperref, enumitem and placeins:

    python build.py

Alternatively, compile `main.tex` with pdfLaTeX, run BibTeX, then compile twice more. The source package includes prebuilt figure PDFs and the bibliography output, so figures need not be regenerated to compile it. `build_assets.py` regenerates tables and figures from lightweight saved data; it never runs workload experiments.

`provenance.json` records input hashes and selected conditions. The data under `data/` are snapshots of the existing reports, not new measurements. Large raw traces and detailed galleries remain under `experiments/`.

This is a working manuscript for review before application use or preprint submission. Its current status is not an arXiv submission, journal submission, or peer-reviewed publication. Repository access remains unchanged. No affiliation, contact address, or venue has been assumed for the author.
