# Demand spread replication

The main experiment crosses 20 fresh workload blocks with three spreads and three capacity multipliers. Each of the 180 workload cases is replayed under all four main configurations, yielding 720 runs. The 120 supplementary runs use the same 60 base-capacity workloads at 4% and 7.5% reserve. The two earlier pilot blocks are excluded from this analysis. CDDRF uses catch-up target inheritance and applies the forward DRF tie-breaker when a potential donor’s share after reclamation equals the recipient’s share, and all 20 workload blocks from the original replication are retained.

- [Complete results tables](complete-breakdown.md)
- [Main run metrics](results.csv) and [manifest](manifest.json)
- [Reserve supplement metrics](reserve-supplement.csv) and [manifest](reserve-supplement-manifest.json)
- [Capacity and spread estimates and paired tests](analysis.json)

From the repository root on Linux, build and run the comparison.

```sh
make -C 'implementations/emulated timing/c' target_drf reverse_drf dpdrf
python3 experiments/runs/spread-replication/run.py ./spread-replay
python3 experiments/runs/spread-replication/run.py --reserve-supplement ./spread-reserves
python3 experiments/runs/spread-replication/analyse.py ./spread-replay/results.csv
```

The experiment maps each workload unit to one second and advances workload time by measured scheduler operations. The reported runs used an Intel Xeon Platinum 8370C. The descriptive tables use arithmetic means across workloads. The analysis also reports medians of within-block changes and ratios as paired effect summaries. Tests compare spreads 0.05 and 0.25 at four times base capacity within each independent workload block. The seven two-sided sign tests comprise four within-policy task-stop changes and three differences between the proportional changes for other configurations and Catch-up DDRF. Proportional contrasts use the ratio of high-spread stops plus one to low-spread stops plus one. Holm's method adjusts the seven p-values.
