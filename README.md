# Distributed Precomputed Dominant Resource Fairness — benchmarks

Private experiment repository for reproducible DRF/PDRF allocation and runtime comparisons.

## Dataset

Place the supplied CSV at `data/cpu_memory_demands_2.csv`. Its required header is exactly `cpu,memory`.

Rows with both components equal to zero are excluded from allocation. A row with one zero component and one positive component is retained.

## Benchmark scenarios

The runner derives baseline capacities from the componentwise sums of all positive-demand rows and multiplies both capacities by each value in `CAPACITY_SCALES`. The current provisional defaults are `0.25,0.5,1.0`; change them in the workflow after confirming the intended scenarios.

## Local execution

```bash
g++ -O3 -std=c++17 -Wall -Wextra -pedantic src/drf_pdrf_compare.cpp -o drf_pdrf_compare
CAPACITY_SCALES=0.25,0.5,1.0 python3 scripts/benchmark.py data/cpu_memory_demands_2.csv ./drf_pdrf_compare
```

The output directory contains a summary, input audit, and per-scenario task allocations.

## Methodological note

The DRF implementation uses a min-heap ordered by accumulated dominant share, with task-index tie-breaking, and stops when the selected task's next demand vector is infeasible. PDRF uses the continuous cycle factor followed by floor-based complete-round allocation. These are the implementations under test; their correspondence to the final paper specification must be checked before interpreting results.
