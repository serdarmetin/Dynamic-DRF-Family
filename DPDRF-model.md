# Dynamic Precomputed Dominant Resource Fairness

DPDRF allocates tasks in a shared resource pool as users arrive and depart. A full Precomputed Dominant Resource Fairness (PDRF) calculation sets a common allocation level. Between full calculations, the scheduler uses that level to size newcomers' allocations and admits them from residual capacity when they fit. A full reallocation applies only the changes in task counts.

This guide follows the [4 December submission](manuscript/draft-04.12.2026/). The manuscript provides the proofs, timing model, and evaluation. The [28 November model notes](docs/archive/model-notes-2026-11-28.md) record the earlier presentation.

## Resource and session model

The pool has fixed capacities $R_r$ for $m$ resource types. Each user $i$ declares a fixed, nonzero vector $d_i$ of nonnegative integer demands per task. Allocating $g_i$ tasks assigns $g_i d_{ir}$ units of resource $r$. Tasks are indivisible. Sessions end externally and release all of the user's resources.

The per-task dominant share is $ds_i=\max_r d_{ir}/R_r$. The allocated dominant share is $q_i=g_i ds_i$. For active users $I$, the allocated and residual quantities are $C_r=\sum_{i\in I}g_i d_{ir}$ and $L_r=R_r-C_r$. Dominant shares use the total capacities $R_r$, including when the extension is configured with a reserve.

| Policy | How allocations change |
| --- | --- |
| DRF | Retains incumbent allocations and assigns additional tasks in dominant-share order as capacity permits. A newcomer may wait for capacity. |
| Resetting DRF (rDRF) | Releases incumbent allocations and rebuilds them when a newcomer cannot be served under the reset rule. |
| DPDRF | Uses the retained level and residual capacity for direct admissions. A full recomputation sets a new target and adjusts the task counts that change. |

## Plain DPDRF

### Establish the allocation level

Let $ds^*=\max_{i\in I}ds_i$ for a nonempty pool. One PDRF subcycle contains $ds^*/ds_i$ task equivalents for each user, so its requirement for resource $r$ is $S_r=\sum_{i\in I}(ds^*/ds_i)d_{ir}$. A pivot is any user with per-task dominant share $ds^*$ and contributes one task to the subcycle. The full calculation is

$$
k=\min_{r:S_r>0}\frac{R_r}{S_r},\qquad
h=k\,ds^*,\qquad
p_i=\left\lfloor\frac{h}{ds_i}\right\rfloor.
$$

Rounding each target count $p_i$ down makes the allocation feasible. The scheduler stores the unrounded level $h$ and the actual allocated quantities as reference totals $C_r^{\mathrm{ref}}$.

The base allocation gives every active user at least one task exactly when $k\ge 1$. A pivot receives $\lfloor k\rfloor$ tasks. A triggered full computation with $k<1$ records a service-guarantee failure and stops the modelled observation before the candidate is applied.

### Handle arrivals and departures

- **Arrival.** Compute the newcomer's proposal $p_i=\lfloor h/ds_i\rfloor$. Admit it if $p_i\ge 1$ and $p_i d_{ir}\le L_r$ for every resource. Otherwise recompute over the whole active pool, including the newcomer. A system starting without a retained level computes one on its first arrival.
- **Departure.** Release the departing user's allocation. If users remain, recompute when $C_r<(1-\varepsilon)C_r^{\mathrm{ref}}$ for every resource with a positive reference total. The study uses $\varepsilon=0.10$, a relative drop from the last full allocation. An empty pool retains its last level and references.
- **Full reallocation.** Apply decreases before increases, retaining tasks common to the old and new allocations. Store the new level and reference totals. Direct admissions and ordinary departures leave those references intact.

With instantaneous event handling, plain DPDRF maintains $h-ds_i<q_i\le h$ between successful full reallocations. Full computation costs $O(nm)$ for $n$ active users and $m$ resource types. Direct admission and departure handling without recomputation cost $O(m)$.

## DPDRF with a configurable reserve

After a successful base allocation, the extension visits users once in ascending order of their base allocated dominant shares $p_i ds_i$, breaking ties by user ID. It grants at most one extra task per user, subject to

$$
C_r+d_{ir}\le(1-\beta)R_r \qquad \text{for every resource }r,
$$

where $\beta\in[0,1)$ is the reserve parameter and $C_r$ includes extras already assigned. If an extra task fails the budget check, the pass skips it and continues. Base allocations are retained even if they already exceed the extension budget.

The scheduler stores $c$, the **base** allocated dominant share of the last user granted an extra task. At arrival, a feasible base proposal may receive one extra task if $c$ exists, $p_i ds_i\le c$, and the combined proposal fits the physical residual capacity. If the extra task fails the fit check, the scheduler admits the base allocation. A failed base proposal triggers recomputation. The departure rule uses post-extension reference totals, and $h$ remains the base level.

The extended share bounds are $h-ds_i<q_i\le h+ds_i$ under instantaneous event handling. Sorting raises the full computation cost to $O(nm+n\log n)$. Direct admission and ordinary departure handling still cost $O(m)$.

Plain DPDRF leaves all base residual capacity available for admissions. At zero reserve, the extension uses the full physical capacity as its budget for extra tasks. A positive reserve limits the extra pass, which can leave more room for arrivals and reduce recomputations at the cost of lower utilisation. The main comparison evaluates the extension at **0% and 7.5% reserve**.

### Worked example

Take capacities $(11,11)$ and two users with per-task demands $(4,2)$ and $(2,4)$. Both have $ds_i=4/11$, so one subcycle uses $(6,6)$. Then $k=11/6$, $h=2/3$, and each user receives one base task. A newcomer requesting $(4,4)$ per task has $ds_i=4/11$ and receives a one-task base proposal. Assume the user with demand $(4,2)$ comes first in the extension's tie order.

| Policy at the last full allocation | Residual capacity before arrival | Newcomer |
| --- | --- | --- |
| Plain DPDRF | $(5,5)$ | One task fits directly. |
| Extension with zero reserve | $(1,3)$ after the first user receives an extra task | The base proposal triggers a full recomputation. |
| Extension with an illustrative 10% reserve | $(5,5)$ because either extra task would exceed the $(9.9,9.9)$ budget | One task fits directly. |

## Further reading

- [System model](manuscript/draft-04.12.2026/sections/03-model.tex)
- [Plain DPDRF](manuscript/draft-04.12.2026/sections/04-plain.tex) and [reserve extension](manuscript/draft-04.12.2026/sections/05-extension.tex)
- [Plain-policy arrival–departure derivations](docs/plain-policy-analysis.md)
- [Implementation guide](implementations/README.md) and [experiment index](experiments/README.md)
