# Working manuscript

This revision compares Rollback DDRF, Catch-up DDRF, and Precomputed DDRF. The main comparison uses 0% and 2% reserve, and the sensitivity analysis also covers 4% and 7.5%. The editable LaTeX entry point is [main.tex](main.tex). From this directory, build the manuscript with LaTeX, BibTeX, and the Elsevier class installed.

```sh
latexmk -pdf main.tex
```

See the [matched benchmark](../../experiments/runs/dynamic-drf-comparison/README.md) for the results and replay commands. The [4 December manuscript](../draft-04.12.2026/) records the earlier study.
