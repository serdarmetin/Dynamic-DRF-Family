# Parameter-development pilots

This folder indexes the pilot studies that helped shape the experimental parameters. It documents how the choices developed before the final comparative experiments. The linked reports retain their original data and settings.

| Pilot | What it informed |
|---|---|
| [Capacity-to-buffer calibration](../experiments/capacity-buffer-pilot/README.md) | How capacity and rounding residues determine the initial buffer; examination of the lower and upper boundaries of the one-pivot-task interval. |
| [Departure-trigger pilot](../experiments/utilization-trigger-pilot/README.md) | Introduction of the 10% relative utilisation-drop trigger to replenish allocations after departures. This tested the mechanism, not the optimality of 10%. |
| [Empirical buffer estimate](../experiments/incremental-drf-pilot/buffer-estimate.md) | Estimation of buffer requirements from fluctuations in arrivals' allocations and departures' releases. |
| [Initial reserve search](../experiments/incremental-drf-pilot/reserve-search-results/README.md) | Initial comparison of extension reserve levels using cutoff-based newcomer allocations. |
| [Reserve trade-off refinement](../experiments/incremental-drf-pilot/reserve-refinement-results/README.md) | Finer reserve comparisons and regressions; informed the representative 7.5% reserve choice while retaining reserve size as a use-case-dependent parameter. |
| [Initial capacity sensitivity](../experiments/incremental-drf-pilot/capacity-sensitivity-results/README.md) | Comparison of initial subcycle multipliers 1.001, 1.5 and 1.999; informed the historical baseline choice of 1.5. |

These studies explain the origin of parameter choices; they do not establish that the choices are universally optimal. The revised C experiment settings and the proposed buffer-linked departure trigger remain to be agreed and tested.

Pilot files remain at the linked locations. Superseded or backtracked experimental paths belong in [obsoloted-trajectories](../obsoloted-trajectories/README.md); comparative experiment reports are indexed under [experiments](../experiments/README.md).
