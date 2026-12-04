# DPDRF working manuscript

This is the author's edited working copy, imported from `dpdrf.tar.gz` on 28 November 2026 and reorganised for section-by-section editing. The earlier repository draft is preserved separately as the [AI-generated initial draft](ai-generated-initial-draft/README.md).

- [Working PDF](DPDRF_working_draft.pdf)
- [Editable source bundle](DPDRF_working_source.zip)
- Build entry files: [single column](main.tex) and [double column](main-double.tex)
- [Shared manuscript source](manuscript.tex)
- [Review and remaining work](REVIEW.md)

## File organisation

| File | Contents |
|---|---|
| `sections/01-introduction.tex` | Introduction |
| `sections/02-related-work.tex` | Related-work placeholder |
| `sections/03-model.tex` | System model and definitions |
| `sections/04-plain.tex` | Plain DPDRF |
| `sections/05-analysis.tex` | Arrival–departure analysis |
| `sections/06-extension.tex` | Extension and reserve control |
| `sections/07-evaluation.tex` | Numerical evaluation |
| `sections/08-discussion.tex` | Discussion |
| `sections/09-conclusion.tex` | Conclusion |
| `sections/10-back-matter.tex` | AI acknowledgement, references, and appendices |

The numbered main sections match filenames 01–09. File 10 is an organisational container: acknowledgements and references remain unnumbered, and appendices retain lettered numbering. Tables and figures remain in their existing directories. No `algorithms/` directory is required; pseudocode stays with its section.

The author's wording, equations, labels, tables, and figures have been retained. The DRF pseudocode's float placement and indentation were adjusted to keep it within the comparison-policy subsection. See `structure-check.json` for source and asset checks.

## Build

With Python and a TeX Live installation containing pdfLaTeX, BibTeX, AMS mathematics, graphicx, booktabs, multirow, float, listings, microtype, hyperref, enumitem and placeins:

    python build.py

The output is `DPDRF_working_draft.pdf`. Existing tables and figures are used by default. Run either layout directly with:

    latexmk -pdf main.tex
    latexmk -pdf main-double.tex

These commands produce `main.pdf` and `main-double.pdf`, respectively. The double-column build requires `elsarticle` and `adjustbox` (provided by `texlive-publishers` and `texlive-latex-extra`, respectively, on Debian and Ubuntu). Both layouts use the same abstract, sections, bibliography, tables, and figures. Edit `manuscript.tex` for the abstract and `sections/` for the body.

`python build.py --refresh-assets` explicitly regenerates assets from saved data and additionally needs NumPy and Matplotlib. It does not run workload experiments. Asset regeneration was not performed for this import.

## Evidence status

This is the current editorial working copy, not a completed revised evaluation. The included numerical data and assets remain historical snapshots; `provenance.json` describes those inputs. The DRF departure-trigger code correction and C port are complete. Native C calibration, independent temporal experiment design, replacement results, experimental-text revision and related work remain pending under the [roadmap](../ROADMAP.md). Source restructuring does not endorse the existing experimental statements or update their evidence.

No experiments, workload replays, or timing benchmarks were run for this integration. Repository visibility and submission status are unchanged.

