# Working manuscript

This revision compares Rollback DDRF, Catch-up DDRF, and Precomputed DDRF. The main comparison uses 0% and 2% reserve, and the sensitivity analysis also covers 4% and 7.5%. The editable LaTeX entry point is [main.tex](main.tex). From this directory, build the manuscript with LaTeX, BibTeX, and the Elsevier class installed.

```sh
latexmk -pdf main.tex
```

The [Results section](sections/07-results.tex) reports paired session-average allocation gaps from Rollback DDRF, resource occupancy, scheduler time, and task stops. It also examines the rare task-count gaps that account for most of the within-workload variance.

See the [matched benchmark](../../experiments/runs/spread-replication/README.md) for the results and replay commands. The [4 December manuscript](../draft-04.12.2026/) records the earlier study.
