# Static capacity-to-buffer pilot

[Experiment overview](../README.md) · [Model and research roadmap](../../DPDRF-model.md)

This is the first synthetic calibration experiment for DPDRF. It examines the map from capacity to residual buffer with one fixed demand set. It does not simulate arrivals, departures, recomputation frequency, or lifetime, and it makes no empirical server-workload claim.

## Configuration

| Parameter | Value |
|---|---:|
| Resources | 2, abstract resource units |
| Users | 200 |
| Demand seed | 20261122 |
| Generation reference capacity | 10,000 units per resource |
| Normal-shaped share-profile center | 0.5 |
| Share-profile spread parameter | 0.15 |
| Sampled subcycle multipliers | 1.000 through 2.000, spacing 0.001 |
| Paired boundary configurations | 1.001 and 1.999 |
| Pivot tasks | 1 for 1 <= k < 2; 2 at k = 2 |

A uniformly chosen reference dominant resource receives an integer demand drawn with normal-shaped weights on the share grid. The other resource demand is drawn uniformly from 0 through the dominant demand minus one. The normal parameters describe this generation reference, not the final dominant-share distribution after capacities are calibrated. All declared demands are then held fixed. They are not measured usage.

The exact calibrated ratio is saved in `summary.json`. Bisection solves the capacity-ratio balance condition

```math
\frac{R_1}{R_2}=\frac{T_1}{T_2},
\qquad
T_r=\sum_i\frac{d_{ir}}{ds_i},
\qquad ds_i=\max_r\frac{d_{ir}}{R_r}.
```

Starting with a seeded random ratio, the implementation brackets the root and bisects a monotone normalized imbalance. The resulting ratio is approximately **0.867409184752**. Its relative balance error is approximately **1.16e-14**. The calibrated floating-point ratio is frozen as an exact rational, and all subsequent allocation and boundary arithmetic uses fractions.

Let `R^(1)` be the smallest capacities on that ratio giving k = 1. Set `R(k) = k R^(1)`. This preserves the ratios `a_i = ds*/ds_i`, and the allocation is `g_i(k) = floor(k a_i)`; k is not floored before multiplying. Capacities are continuous quantities in this calibration; demands and task counts are integers. Independently rounding each capacity would change the balancing ratio and prescribed k.

At k = 1, the actual dominant shares have mean approximately **0.00357965**, population standard deviation **0.00117564**, and coefficient of variation **0.328424**. At other k values the shares all scale by 1/k; their ratios and coefficient of variation remain unchanged. These measured quantities, rather than the reference generation parameters alone, characterize the tested demand composition.

## Results

| k | Pivot tasks | Total tasks | Resource 1 buffer | Resource 1 residual fraction | Resource 2 buffer | Resource 2 residual fraction |
|---:|---:|---:|---:|---:|---:|---:|
| 1.000 | 1 | 334 | 354,343.73 | 26.77% | 412,189.85 | 27.01% |
| 1.001 | 1 | 336 | 346,860.60 | 26.17% | 408,302.08 | 26.73% |
| 1.999 | 1 | 771 | 368,777.58 | 13.93% | 411,004.45 | 13.47% |
| 2.000 | 2 | 774 | 357,139.45 | 13.49% | 401,740.69 | 13.16% |

![Residual buffer versus capacity](results/capacity_buffer.svg)

The first panel includes exact threshold locations and one-sided residual fractions, with connecting lines as visual guides. The second uses the 1,001 sampled capacity settings. The right endpoint k = 2 is included to expose the transition to two pivot tasks; it is not part of the one-pivot-task regime.

There are **432 distinct task-count thresholds strictly inside (1,2)**, and one further threshold at k = 2. Across (1,2], these cause 440 user-task increments, some simultaneous. The exact threshold table records all affected user IDs and residuals immediately before and after each jump.

Over 1 <= k < 2, exact-threshold enumeration gives these residual-fraction infima and suprema (reported approximately):

| Resource | Infimum | Supremum |
|---|---:|---:|
| 1 | 13.15% | 26.79% |
| 2 | 13.00% | 27.03% |

Absolute residuals stay within roughly **329,714–410,586 units** for resource 1 and **370,171–430,821 units** for resource 2. These are bounds observed across the enumerated one-sided threshold values for this demand set, not workload-independent estimates.

The paired configurations give the pivot the same one task, but total tasks increase from **336 to 771**. The absolute resource-1 buffer increases modestly, while the resource-2 buffer decreases slightly. Residual fractions approximately halve. More capacity therefore does not map monotonically to a larger absolute buffer, nor does capacity near the upper regime boundary necessarily maximize residual capacity.

## Why the residual is nonmonotone

With fixed scaled demands and capacity ratio, write

```math
a_i=\frac{ds^{\ast}}{ds_i},
\qquad
S_r=\sum_i a_i d_{ir},
\qquad
L_r(k)=kR_r^{(1)}-\sum_i\lfloor ka_i\rfloor d_{ir}.
```

Then the exact decomposition is

```math
L_r(k)=k(R_r^{(1)}-S_r)
+\sum_i\{ka_i\}d_{ir},
```

where braces denote the fractional part. Hence

```math
0\le L_r(k)
<k(R_r^{(1)}-S_r)+\sum_i d_{ir}.
```

At perfectly balanced continuous capacities, `R_r^(1) = S_r` for both resources. The absolute residual then consists entirely of task-rounding remainders, with a k-independent upper envelope. In this calculation, bisection leaves a negligible continuous slack in one resource, retained exactly in the arithmetic.

Between task-count thresholds, absolute residual grows linearly with capacity. At a threshold it falls by the demand of the newly assigned tasks. This produces the observed sawtooth pattern. No assumption of uniformly distributed rounding remainders is needed for the identity or bound.

## Validation and interpretation

The run checked capacity-ratio balance, nonnegative residuals, positive service, invariant share ratios under scaling, and exact task changes at every enumerated threshold. `validate.py` also checks hand-computable fractional and integer boundaries, simultaneous increments, the residual decomposition, and agreement with a direct PDRF calculation using shares recomputed at the actual capacities. Exact fractions prevent floating-point floors from moving tasks across threshold boundaries.

This deterministic pilot uses one generated demand set. There are no repeated stochastic runs or confidence intervals; the seed is a reproducibility identifier, not evidence of generality. This pilot establishes a calibration map and illustrates why buffer size must be measured directly. It does not establish the effect of buffer size on recomputation intervals or identify a useful dynamic operating regime.

For follow-up capacity comparisons, select configurations using their actual two-resource residual vectors and allocation counts, rather than calling the upper capacity boundary a maximum-buffer setting. Additional demand sets and separate spread series will determine how representative this calibration is before any broad inference.

## Files and reproduction

- `run_pilot.py`: demand generation, randomized-start bisection, exact allocation, sweep, threshold enumeration, plots, and checksums.
- `validate.py`: focused arithmetic and boundary checks.
- `results/demands_and_ratios.csv`: all input demands, exact initial shares and scaling ratios, and paired user allocations.
- `results/capacity_sweep.csv`: all 1,001 capacity settings and measured buffers, resource use, and allocations.
- `results/threshold_events.csv`: every exact threshold in (1,2], one-sided residuals, and affected users.
- `results/boundary_comparison.csv`: k = 1, 1.001, 1.999, and 2.
- `results/summary.json`: parameters, exact calibrated capacities, measured share statistics, checks, and CSV SHA-256 hashes.
- `results/capacity_buffer.svg`: figure.

From the repository root:

```sh
python experiments/capacity-buffer-pilot/validate.py
python experiments/capacity-buffer-pilot/run_pilot.py --output /tmp/dpdrf-capacity-buffer-pilot-rerun
```

The numerical core uses Python's standard library (Python 3.12.14 used here). Plotting used matplotlib 3.10.8. Add `--no-plots` to run without matplotlib. The raw inputs and exact capacity ratio are retained to make allocation reconstruction independent of random-number-generation details.
