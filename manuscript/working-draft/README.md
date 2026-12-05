# DPDRF working manuscript

This directory contains the editable manuscript. The [4 December arXiv submission source](../draft-04.12.2026/) is kept separately. Earlier drafts are indexed under [manuscript](../).

- [Single-column build entry](main.tex)
- [Double-column build entry](main-double.tex)
- [Shared manuscript source and abstract](manuscript.tex)
- [Bibliography](references.bib)

| Source | Contents |
| --- | --- |
| `sections/01-introduction.tex` | Introduction |
| `sections/02-related-work.tex` | Related work |
| `sections/03-model.tex` | System model and definitions |
| `sections/04-plain.tex` | Plain DPDRF |
| `sections/05-extension.tex` | Extension and reserve control |
| `sections/06-experimental-design.tex` | Experimental design |
| `sections/07-results.tex` | Results |
| `sections/08-discussion.tex` | Discussion |
| `sections/09-conclusion.tex` | Conclusion |
| `sections/10-back-matter.tex` | Availability, AI declaration, references, and appendices |
| `tables/` and `figures/` | Assets used by the manuscript |

## Build

From this directory, build either layout with LaTeX and BibTeX installed.

```sh
latexmk -pdf main.tex
latexmk -pdf main-double.tex
```

The double-column layout requires `elsarticle` and `adjustbox`. Both builds use the tables and figures already in this directory. See the [experiment index](../../experiments/runs/README.md) for the benchmark data and replay instructions.
