# DPDRF model

# 1. Within-partition operation

Assume the partition can allocate at least one full round of subcycle iteration and every admitted user receives at least one task. A proposed allocation of zero tasks does not satisfy this service assumption.

## Temporal setting

The cluster has fixed capacities \(R_r\). User \(i\) is active from arrival \(a_i\) until departure \(b_i\). While active, user \(i\) specifies their Leontief constraints through a fixed per-task demand vector \(d_i\). The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under the cluster's finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated. Each task has dominant share \(ds_i=\max_r d_{ir}/R_r\). A departure releases the user's entire allocation. Allocations are constant between events.

## Allocation rule

1. Initialize with a full PDRF allocation. Store its common target \(h\), each active user's task count \(g_i\), and the residual capacity vector.
2. When user \(i\) arrives, compute \(g_i=\lfloor h/ds_i\rfloor\). If \(g_i\ge 1\) and \(g_i d_{ir}\) fits in the residual capacity for every resource \(r\), assign those tasks, subtract their demands from the residual, and keep incumbent task counts and \(h\).
3. If the proposed task count is zero or the allocation does not fit, try to run PDRF for all active users, including the newcomer. Replace \(h\) and update the residual capacity and task counts.
4. When a user departs, add their allocated resources to the residual and remove the user from the active set. Keep \(h\) and all remaining allocations. The first allocation requires initialization if no target exists yet.

Apply a full recomputation by changing each user's count by \(\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}\), with an old count of zero for the newcomer. Release tasks where counts decrease, then start tasks where counts increase. Retained tasks can continue undisturbed in the pooled-capacity model.

## Pointwise fairness

When a full PDRF allocation uses \(g_i=\lfloor h/ds_i\rfloor\), arrivals and departures preserve this relation until the next full allocation. With \(q_i=g_i ds_i\), we have \(h-ds_i<q_i\le h\). Thus each active user is less than one of their own tasks' dominant share behind the largest allocated dominant share. The target can change at each full allocation. Fairness is evaluated within each allocation interval.

## Evaluation

- **Arrival and departure scenarios.** Use arrival times and session durations to generate an event trace. Poisson arrivals and independent exponential durations are a proposed baseline. To study duration variability, reuse arrival times and hold mean duration fixed while varying its distribution.
- **Rolling utilization.** For each resource, divide allocated capacity by total capacity and average over a rolling time window, weighting each allocation by the time it was in force.
- **Use of residual capacity.** Record the fraction of arrivals assigned a positive task count from residual capacity and the amount of each resource they consume. Count zero-task arrivals separately. Measure the use of each partition’s residual capacity and of the shared pool while it exists.
- **Recomputation cost.** Record the frequency and computation time of full allocations. A comparison with fresh PDRF at every event can use the same trace.
- **Applying allocations.** Count task starts and stops separately. At initialization the number of starts equals the full assignment. For each subsequent full recomputation, count \(\sum_i|\Delta g_i|\) task operations across active users, including the newcomer. Report mean starts, stops, and total operations per subsequent full recomputation. Exclude initialization, arrivals handled from residual capacity, and departures from this average. Report it as unavailable if there are no subsequent full recomputations.

# 2. Preliminary partitioning and capacity allocation

## Partition configuration and service minimum

Group users into logical partitions by fixed intervals of cluster-wide dominant share \(ds_i=\max_r d_{ir}/R_r\). Use this normalization within every partition. Choose the number and boundaries at initialization and revisit them only during explicit reconfiguration. The highest interval covers larger demands, including newcomers above the current global maximum. Users stay in their designated partition. Logical partitions can share physical machines.

For a nonempty partition \(c\), let \(ds_c^*=\max_{i\in c}ds_i\). Its first full subcycle requires
\[
F_{cr}=\sum_{i\in c}\left\lfloor\frac{ds_c^*}{ds_i}\right\rfloor d_{ir}.
\]
This is the cost of one task per user plus the extra tasks required by the subcycle. The extra task count increases at integer thresholds of \(ds_c^*/ds_i\). If the largest share is less than twice the smallest, the first subcycle gives exactly one task per user. Use this sensitivity to guide interval selection and test candidate boundaries by checking \(\sum_c F_{cr}\le R_r\) for each resource. One full subcycle is a minimum, and partitions can receive capacity for more.

## Assigning partition budgets

Reserve the first-subcycle vectors \(F_c\) when jointly feasible. A proposed upper-level rule treats each partition as a PDRF participant, with \(F_c\) as its demand vector for allocating capacity beyond the minimum. A heuristic at this level can tighten the packing of partition budgets. Keep ordinary PDRF within each partition so unused capacity remains available for arrivals.

Equal subcycle counts give higher continuous per-user dominant shares to partitions with larger \(ds_c^*\). Upper-level PDRF would balance dominant shares of additional capacity across partitions. A fairness criterion for total budgets and for comparing users across partitions remains open.

## Arrivals, departures, and local reallocations

Use the designated partition's current target for an arriving user. If a positive task count fits, keep incumbent allocations and the target. If it cannot be served at that target, try a full local PDRF allocation that funds at least one subcycle for the enlarged demand set. Each partition recomputes independently. Departures leave released resources in the partition for future arrivals, and its baseline budget stays in force until a global rebalance.

Any remaining shared pool can temporarily subsidize arrivals and may shrink to zero. Capacity drawn for an arrival can remain with the partition for its next local reallocation. A newcomer stays in the designated partition, since placing the user in a higher interval can change later subcycle costs and give users with the same \(ds_i\) different allocations.

## Global rebalance and capacity limits

A global rebalance redistributes the entire cluster capacity from scratch among the configured partitions using their current demand sets, including the newcomer. A global rebalance is triggered if the designated partition cannot serve the newcomer with at least one full subcycle for the enlarged demand set after local recomputation, including any available subsidy.

When a newcomer raises the global \(ds^*\), it also raises the highest partition's \(ds_c^*\). This adds the newcomer's task and can increase incumbent task counts in the first subcycle. If the highest partition is running more than one subcycle, try local recomputation. If it is running one, the proposed shortcut is to trigger a global rebalance directly. Unused budget can occasionally make a local allocation feasible even in the one-subcycle regime.

If the first-subcycle minima do not fit under the configured intervals, consider explicit reconfiguration. If \(\sum_i d_{ir}>R_r\) for any resource, even one task per user is infeasible under pooled capacity, regardless of the partition boundaries. Admission or waiting policy under infeasibility remains open.

For fixed memberships, computing first-subcycle costs and running PDRF across partitions can take \(O(nm)\) for \(n\) users and \(m\) resource types. Whether a complete rebalance matches that cost depends on the budget distribution heuristic.
