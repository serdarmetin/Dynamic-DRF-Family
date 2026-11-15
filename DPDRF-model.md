# DPDRF model

# 1. Within-partition operation

Assume the partition can allocate at least one full round of subcycle iteration and every admitted user receives at least one task. A proposed allocation of zero tasks does not satisfy this service assumption.

## Temporal setting

The cluster has fixed capacities \(R_r\). User \(i\) is active from arrival \(a_i\) until departure \(b_i\). While active, user \(i\) specifies their Leontief constraints through a fixed per-task demand vector \(d_i\). The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under the cluster's finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated. Each task has dominant share \(ds_i=\max_r d_{ir}/R_r\). A departure releases the user's entire allocation. Allocations are constant between events.

## Allocation rule

1. Initialize with a full PDRF allocation. Store its common target \(h\), each active user's task count \(g_i\), and the residual capacity vector.
2. When user \(i\) arrives, compute \(g_i=\lfloor h/ds_i\rfloor\). If \(g_i d_{ir}\) fits in the residual capacity for every resource \(r\), assign those tasks, subtract their demands from the residual, and keep incumbent task counts and \(h\).
3. If the proposed allocation does not fit, run PDRF for all active users, including the newcomer. Replace \(h\) and update the residual capacity and task counts.
4. When a user departs, add their allocated resources to the residual and remove the user from the active set. Keep \(h\) and all remaining allocations. The first allocation requires initialization if no target exists yet.

Apply a full recomputation by changing each user's count by \(\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}\), with an old count of zero for the newcomer. Release tasks where counts decrease, then start tasks where counts increase. Retained tasks can continue undisturbed in the pooled-capacity model.

## Pointwise fairness

When a full PDRF allocation uses \(g_i=\lfloor h/ds_i\rfloor\), arrivals and departures preserve this relation until the next full allocation. With \(q_i=g_i ds_i\), we have \(h-ds_i<q_i\le h\). Thus each active user is less than one of their own tasks' dominant share behind the largest allocated dominant share. The target can change at each full allocation. Fairness is evaluated within each allocation interval.

## Evaluation

- **Arrival and departure scenarios.** Use arrival times and session durations to generate an event trace. Poisson arrivals and independent exponential durations are a proposed baseline. To study duration variability, reuse arrival times and hold mean duration fixed while varying its distribution.
- **Rolling utilization.** For each resource, divide allocated capacity by total capacity and average over a rolling time window, weighting each allocation by the time it was in force.
- **Use of residual capacity.** Record the fraction of arrivals assigned a positive task count from residual capacity and the amount of each resource they consume. Count zero-task arrivals separately. Treat residual capacity as one pool.
- **Recomputation cost.** Record the frequency and computation time of full allocations. A comparison with fresh PDRF at every event can use the same trace.
- **Applying allocations.** Count task starts and stops separately. At initialization the number of starts equals the full assignment. For each subsequent full recomputation, count \(\sum_i|\Delta g_i|\) task operations across active users, including the newcomer. Report mean starts, stops, and total operations per subsequent full recomputation. Exclude initialization, arrivals handled from residual capacity, and departures from this average. Report it as unavailable if there are no subsequent full recomputations.

# 2. Preliminary partitioning and capacity allocation

## Partition configuration

Group users into logical partitions by intervals of cluster-wide dominant share \(ds_i=\max_r d_{ir}/R_r\), aiming for low within-partition variance. Use the same cluster-wide normalization in each partition's allocations. Choose the number of partitions and interval boundaries at initialization and revisit them during explicit system reconfiguration. Runtime rebalancing changes capacity budgets for the configured partitions. Logical partitions may share physical machines.

## Full-subcycle minimum and baseline budgets

For a nonempty partition \(c\), let \(ds_c^*=\max_{i\in c}ds_i\). One full subcycle requires, for each resource \(r\),
\[
F_{cr}=\sum_{i\in c}\left\lfloor\frac{ds_c^*}{ds_i}\right\rfloor d_{ir}.
\]
Reserving this vector grants every included user at least one task. The minimum is jointly feasible if \(\sum_c F_{cr}\le R_r\) for every resource. Variance can inform the choice of intervals, while the componentwise capacity check establishes feasibility for the current demand set. Partitions may receive more than one full subcycle. The fairness criterion for balancing capacity beyond the minimum remains open.

## Independent reallocations and the shared residual pool

Each partition runs full PDRF on its own event schedule. Route a newcomer by their \(ds_i\) interval and use the partition's current target to propose an allocation. A positive task count may be funded from the partition's available capacity and, when needed, the shared residual pool. Capacity drawn for the newcomer may remain with the partition during its next local PDRF reallocation.

Each partition retains a baseline vector \(B_c\) until a global budget rebalance. Departures free capacity within that baseline for the partition's own use. After settling an allocation with usage \(U_{cr}\), the partition keeps \(\max(B_{cr},U_{cr})\) and returns only the excess of its holdings over that amount to the shared pool, componentwise.

## Runtime budget rebalance

Consider a global rebalance when a partition cannot fund one full subcycle for its demand set even with the shared pool, and other partitions can fund more than one. A feasible transfer must cover the shortfall in every resource and preserve at least one full subcycle for each nonempty donating partition. If the minimum cannot be met, the admission or waiting policy still needs to be specified.

For fixed intervals, computing first-subcycle requirements and running PDRF across all partitions can take \(O(nm)\) for \(n\) users and \(m\) resource types. Matching one full PDRF run asymptotically also requires a budget distribution rule within that cost. The distribution rule, inter-partition fairness measure, interval selection method, and handling of infeasible arrivals are open design decisions.
