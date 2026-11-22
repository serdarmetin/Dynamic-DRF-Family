# Dynamic Precomputed Dominant Resource Fairness

## Purpose and scope

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. A fitting arrival receives the allocation implied by the current target without changing incumbent allocations; departures replenish the buffer. A full allocation is recomputed when the newcomer cannot be served at that target. The intended benefit is fewer recomputations and fewer task starts and stops at an acceptable utilization cost.

The primary model is a single resource pool under an explicit minimum-capacity assumption. The same operation can be used within logical partitions. Partitioning is an optional, preliminary extension for addressing the service-capacity requirement; completing the standalone model does not depend on completing that extension.

Fairness is evaluated within each allocation interval. The model does not provide compensation for past allocations across full recomputations. Dynamic performance is compared with fresh static PDRF on the same event trace. For the partitioned extension, fairness at the two levels and discrepancy from unpartitioned DRF are complementary arguments; individual equivalence to unpartitioned DRF is not required.

## Document structure

1. Single-pool operation and service assumption.
2. Stochastic analysis of the single pool.
3. Optional partitioning and global capacity allocation.
4. Fairness analysis of the partitioned allocation.
5. Evaluation design.
6. Research status and remaining work.

## 1. Single-pool operation

### 1.1 Resources, users, and sessions

There are $m$ resource types with fixed total capacities $R_r>0$. The pool being operated has capacities $B_r>0$; for the standalone system, $B_r=R_r$. In the partitioned extension, $B_r$ is the partition's assigned budget between global rebalances.

User $i$ is active from arrival $a_i$ until departure $b_i$. During this session, the user specifies fixed Leontief constraints through a nonzero, nonnegative integer per-task demand vector $d_i$. The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated.

Use total system capacity to define dominant share everywhere:

```math
ds_i=\max_r\frac{d_{ir}}{R_r}>0.
```

The task count currently allocated to user $i$ is $g_i$, and residual capacity is $L_r=B_r-\sum_i g_i d_{ir}$. A departure releases the user's entire allocation. Allocations are constant between events.

### 1.2 Full PDRF allocation and minimum service

For a nonempty active set, define

```math
ds^{\ast}=\max_i ds_i,
\qquad
S_r=\sum_i\frac{ds^{\ast}}{ds_i}d_{ir},
\qquad
k=\min_{r:S_r>0}\frac{B_r}{S_r}.
```

The full allocation sets

```math
h=kds^{\ast},
\qquad
g_i=\left\lfloor k\frac{ds^{\ast}}{ds_i}\right\rfloor
=\left\lfloor\frac h{ds_i}\right\rfloor.
```

Keep $k$ unrounded and floor only the final task count. Feasibility follows from $\sum_i g_i d_{ir}\le kS_r\le B_r$.

The operating premise is capacity for at least one full round of subcycle iteration: $k\ge1$, equivalently $B_r\ge S_r$ for every resource. It guarantees at least one task per active user. A zero-task proposal does not satisfy positive service. The integer cost $\sum_i\lfloor ds^{\ast}/ds_i\rfloor d_{ir}$ can be smaller than $S_r$; covering that cost alone does not establish $k\ge1$ for this calculation.

For the standalone model, minimum service is an assumption. How to handle a population violating it is unresolved; the optional partition scheme attempts to enlarge the supported operating regime.

### 1.3 Event rules

1. **Initialization.** Run a full PDRF allocation for the initial nonempty set. Store $h$, the current task counts, and the residual vector. If the system begins empty with no target, initialize at its first arrival.
2. **Arrival.** For newcomer $i$, calculate $\lfloor h/ds_i\rfloor$. If this count is positive and its resource demand fits $L_r$ for every $r$, assign it and keep the incumbent counts and $h$.
3. **Recomputation.** If the newcomer cannot be served by that rule, try a full PDRF allocation for the enlarged user set. A successful recomputation replaces $h$ and the task counts. The service premise must hold for that set; no rejection, waiting, or capacity-expansion policy is specified here.
4. **Departure.** Remove the user and return all their allocated resources to the pool. Keep the incumbent counts and $h$, retaining the target even if the pool temporarily empties.

Apply a full recomputation through $\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}$, with the newcomer's old count equal to zero. Release decreases before starting increases. Tasks retained by incumbents can continue undisturbed in the pooled-capacity model.

### 1.4 Fairness within an allocation interval

Until the next full recomputation, the event rules preserve $g_i=\lfloor h/ds_i\rfloor$. Therefore, with $q_i=g_i ds_i$,

```math
h-ds_i<q_i\le h.
```

Each active user is less than one of their own tasks' dominant share behind the largest currently allocated dominant share. The target may change at each full allocation; this statement does not compare cumulative service across intervals.

## 2. Single-pool stochastic analysis

This analysis holds $B_r$ fixed and uses the share definition in Section 1. For the standalone system, set $B_r=R_r$. It describes operation up to a recomputation trigger separately from the feasibility of its resulting allocation.

### 2.1 Arrival and departure model

Arrivals form a Poisson process with rate $\lambda>0$. Sessions have independent exponential durations with departure rate $\delta>0$ and mean $\tau=1/\delta$. Demand vectors are independent draws, independent of arrivals and session durations, and remain fixed during a session. Departures release the entire allocation. Allocation changes are instantaneous in this stochastic model; computation and execution costs are evaluated separately.

### 2.2 Integer demand generation

Use $d_{ir}$ for absolute integer per-task demands, $d_{ir}/R_r$ for normalized demands, and $ds_i=\max_r d_{ir}/R_r$. Choose the unique dominant resource $j$ with probability $1/m$. Assume $R_r\ge1$ in the chosen resource units.

Conditional on $j$, sample its positive integer demand $\ell$ with normal-shaped probabilities on the dominant-share scale,
```math
w_j(\ell)=
\frac{\exp[-(\ell/R_j-\mu_{ds})^2/(2\sigma_{ds}^2)]}
{\sum_{v=1}^{\lfloor R_j\rfloor}\exp[-(v/R_j-\mu_{ds})^2/(2\sigma_{ds}^2)]},
\qquad \ell=1,\ldots,\lfloor R_j\rfloor,
```
with $\sigma_{ds}>0$. Set $d_{ij}=\ell$ and $ds_i=\ell/R_j$. For every $r\ne j$, independently sample
```math
d_{ir}\sim\mathrm{Unif}\{0,\ldots,\lceil R_rds_i\rceil-1\}.
```
The strict inequality $d_{ir}<R_rds_i$ ensures a unique dominant resource.

The parameters $\mu_{ds}$ and $\sigma_{ds}$ control the distribution's center and spread. Discretization and restriction to feasible values change its actual mean and variance. The finite discrete model is the specification used in the sums below. A continuous normal density with negligible out-of-range probability can be used as an approximation, with its error assessed separately.

Let $\mathcal D$ be the finite support of generated vectors. With $M_r(x)=\lceil R_rx\rceil$, a vector $d$ with unique dominant resource $j$ has probability
```math
\pi(d)=\frac1m w_j(d_j)\prod_{r\ne j}\frac1{M_r(ds(d))}.
```
Each vector identifies its dominant resource uniquely, so these probabilities sum to one.

### 2.3 State and arrival fit

The state $S$ consists of the active demand composition, task counts, target $h$, and residual capacities $L_r=B_r-\sum_i g_i d_{ir}$. The newcomer task count is

```math
g(d;h)=\left\lfloor\frac h{ds(d)}\right\rfloor.
```

For this fixed-target analysis, positive service is a premise: $g(d;h)\ge1$ for each arriving demand type of positive probability. It is not an additional event whose probability is multiplied into the fit calculation. The general operational rule in Section 1 also handles zero-task proposals by triggering recomputation; the formulas here apply to the stated positive-service regime.

Define the fit set and probability

```math
A(h,L)=\{d\in\mathcal D:g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```

Let $S^{+d}$ denote the state after a fitting arrival of type $d$, which subtracts $g(d;h)d_r$ from residual capacity, and let $S^{-i}$ denote the state after user $i$ departs, which adds $g_i d_{ir}$. Both transitions retain $h$. A nonfitting arrival triggers recomputation.

#### Finite state representation

Under the fixed-target and positive-service premises above, the demand types present initially and possible during the interval form a finite set. Initial types outside $\mathcal D$, if any, can be included with zero arrival probability.

Let $n_d$ be the active user count of type $d$. The residual capacity is

```math
L_r=B_r-\sum_d n_d g(d;h)d_r.
```

Because session durations are independent exponentials with common departure rate $\delta$, departures of type $d$ have rate $n_d\delta$. Fitting arrivals of type $d$ have rate $\lambda\pi(d)$. Identical users need no individual identities for this analysis. Grouping is an analytical simplification and adds no requirement to the allocation implementation.

Each active user holds a positive integer amount of at least one resource. Consequently

```math
\sum_d n_d\le N,
\qquad N=\left\lfloor\sum_r B_r\right\rfloor.
```

This is a crude bound in the chosen integer resource units. Finite demand support and bounded counts give finitely many feasible states at this fixed $h$. The first-event equations below therefore form a finite linear system, even though enumerating it may be expensive.


### 2.4 Event probabilities and resource changes

With $n$ current users, the expected time to the next event is $1/(\lambda+n\delta)$. The next-event probabilities are
```math
\Pr(\text{arrival served from residual})=\frac{\lambda p(h,L)}{\lambda+n\delta},
```
```math
\Pr(\text{arrival triggering recomputation})=\frac{\lambda[1-p(h,L)]}{\lambda+n\delta},
\qquad
\Pr(\text{departure})=\frac{n\delta}{\lambda+n\delta}.
```
Thus the current recomputation intensity is $\lambda[1-p(h,L)]$.

The current expected residual change per unit time contributed by departures and arrivals served from residual is
```math
\delta(B_r-L_r)-\lambda\sum_{d\in A(h,L)}\pi(d)g(d;h)d_r.
```
Recomputation contributes an additional change to residual capacity. This expression accounts for ordinary events only.

### 2.5 Time and accumulated utilization until recomputation

Let $\theta$ be the random time from the current state $S$ until the arrival triggering the next full recomputation. Define

```math
T(S)=\mathbb E[\theta\mid S],
\qquad
Q_r(S)=\mathbb E\!\left[
\int_0^\theta\left(1-\frac{L_r(s)}{B_r}\right)\,ds
\,\middle|\,S\right].
```

Here $s$ measures elapsed time from the present. Both quantities have units of time: utilization of one half for two hours contributes one hour to the integral. The interval excludes the allocation after the triggering arrival.

Conditioning on the next event gives

```math
T(S)=
\frac{
1+\lambda\sum_{d\in A(h,L)}\pi(d)T(S^{+d})
+\delta\sum_{i=1}^{n}T(S^{-i})
}{\lambda+n\delta},
```

```math
Q_r(S)=
\frac{
1-L_r/B_r+\lambda\sum_{d\in A(h,L)}\pi(d)Q_r(S^{+d})
+\delta\sum_{i=1}^{n}Q_r(S^{-i})
}{\lambda+n\delta}.
```

An arrival triggering recomputation ends the interval and has zero continuation time. These equations retain demand composition because different departing users release different resource vectors; grouping identical types is sufficient under the exponential-session model.

#### Finite expected time to the recomputation trigger

From any feasible state, $N+1$ consecutive arrivals without an intervening departure must trigger recomputation by the last arrival. Before the trigger, the probability that the next event is an arrival is at least

```math
a=\frac{\lambda}{\lambda+N\delta}>0.
```

Thus each block of at most $N+1$ events has conditional probability at least $\varepsilon=a^{N+1}$ of reaching the trigger. The number of event blocks needed is bounded in expectation by $1/\varepsilon$. Every event holding time has conditional mean at most $1/\lambda$, so

```math
\frac1\lambda\le T(S)\le
\frac{N+1}{\lambda\varepsilon}<\infty,
\qquad
0\le Q_r(S)\le T(S).
```

The upper bound establishes finiteness rather than a useful numerical performance estimate. Absorption at the trigger occurs almost surely, giving unique finite solutions of the interval equations. This result does not establish feasibility of the allocation performed after the trigger.

#### Expected number of arrivals served from the buffer

Let $A_{\mathrm{buf}}(S)$ be the expected number of arrivals served from residual capacity before the next recomputation. The Poisson arrival count up to the stopping time $\theta$, including the triggering arrival, has expectation $\lambda T(S)$. This follows by stopping its compensated counting process, using the finite expectation established above. Exactly one arrival terminates the interval. Therefore

```math
A_{\mathrm{buf}}(S)=\lambda T(S)-1.
```

Departures can replenish the buffer during this interval and are already included in the state evolution.

### 2.6 Task operations at the next full recomputation

For a nonfitting newcomer of type $d$, let $g_i$ and $g_i'$ be incumbent user $i$'s allocations before and after PDRF recomputation. Let $g_{\mathrm{new}}'$ be the newcomer's new allocation and write $[x]_+=\max(x,0)$. Provided the recomputation supplies the assumed feasible positive-service allocation, define

```math
C_+(S,d)=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}[g_i'-g_i]_+,
\qquad
C_-(S,d)=\sum_{i\text{ incumbent}}[g_i-g_i']_+.
```

Thus the total number of task operations at that recomputation is

```math
C_+(S,d)+C_-(S,d)
=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}|g_i'-g_i|.
```

Retained incumbent tasks contribute zero operations. Release decreases before applying increases, as in Section 1.

Let $V_+(S)$ and $V_-(S)$ be the expected starts and stops at the next full recomputation. Conditioning on the next event gives

```math
V_\pm(S)=
\frac{
\lambda\sum_{d\in A(h,L)}\pi(d)V_\pm(S^{+d})
+\delta\sum_{i=1}^{n}V_\pm(S^{-i})
+\lambda\sum_{d\notin A(h,L)}\pi(d)C_\pm(S,d)
}{\lambda+n\delta}.
```

The first two terms continue toward recomputation; the last incurs the terminal cost. Starts for fitting arrivals and stops due directly to departures are excluded from $V_\pm$, as are initialization operations. These events still change the state.

If some terminal recomputation is infeasible, its $C_\pm$ values require a specified failure policy. The unconditional interval operation equations cannot be evaluated by silently discarding such outcomes. The waiting-time and pre-trigger utilization equations do not require that terminal allocation to succeed.

### 2.7 Conditional long-run performance

Let $S_j$ be the state immediately after full recomputation $j$, including its new target. Assume sustained feasible operation and a stationary, ergodic regime for this sequence, with finite mean interval duration. Let $\nu(S)$ be the distribution of starting states sampled at recomputations, rather than at arbitrary times. This stationary regime has not been established for the current operational specification.

Define

```math
\overline T=\sum_S\nu(S)T(S).
```

Then the long-run full-recomputation rate is

```math
f=\frac1{\overline T}.
```

The time-averaged utilization of resource $r$ is

```math
U_r=\frac{\sum_S\nu(S)Q_r(S)}{\overline T}.
```

This is a ratio of expected accumulated utilization to expected duration. It is not the average of $Q_r(S)/T(S)$ over starting states, nor the expected random interval-average utilization. It also does not by itself specify transient rolling-window behavior.

The mean task operations per subsequent full recomputation and their rate per unit time are

```math
\overline V=\sum_S\nu(S)[V_+(S)+V_-(S)],
\qquad
\text{operation rate at full recomputations}
=\frac{\overline V}{\overline T}.
```

These exclude task operations at ordinary fitting arrivals and departures. Initialization is excluded.

When all arrivals are either served from the buffer or trigger a full recomputation, the long-run fraction served from residual capacity is

```math
1-\frac f\lambda
=1-\frac1{\lambda\overline T}.
```

The resulting bound $f\le\lambda$ is consistent with recomputation occurring only at arrivals.

Unrestricted Poisson arrivals and finite capacities do not automatically guarantee sustained positive service. The minimum-capacity premise supports local feasible operation but does not establish an indefinitely feasible stochastic process. A policy or scope resolving eventual infeasible populations is still required before these conditional long-run formulas can be asserted for the complete system.

## 3. Optional partitioning and global capacity allocation

This is a preliminary extension. It seeks budgets that support at least one full local subcycle in each nonempty partition. The number and boundaries of partitions are system parameters chosen at initialization and revisited only through explicit reconfiguration.

### 3.1 Membership and subcycle requirements

Group users into logical partitions using intervals of cluster-wide dominant share $ds_i=\max_r d_{ir}/R_r$. Membership is determined by these intervals; users do not move to a different interval merely because another partition has room. Logical partitions need not correspond to physical clusters. The highest interval accommodates newcomers above the current global maximum.

For partition $c$, define

```math
ds_c^{\ast}=\max_{i\in c}ds_i,
\qquad
S_{cr}=\sum_{i\in c}\frac{ds_c^{\ast}}{ds_i}d_{ir},
\qquad
F_{cr}(k)=\sum_{i\in c}
\left\lfloor k\frac{ds_c^{\ast}}{ds_i}\right\rfloor d_{ir}.
```

Use $F_c(1)$ for the integer first-subcycle demand vector throughout. Each user receives at least one task in this vector. If the largest share in a partition is less than twice its smallest, this vector assigns exactly one task per user. Task counts increase at integer thresholds of $ds_c^{\ast}/ds_i$.

The preliminary capacity check is $\sum_cF_{cr}(1)\le R_r$ for every resource. Actual acceptance must also check the budgets produced by the upper-level allocator.

### 3.2 Iterative initialization

First test the full user set with the single-pool calculation of Section 1. If it supports $k\ge1$ on the full capacity, run unpartitioned. Otherwise, let $D=ds^{\ast}$ for initialization and repeatedly bisect the dominant-share intervals over $[0,D]$, giving candidate counts $C=2,4,8,\ldots$. Use a consistent convention assigning every boundary user to exactly one interval, with $D$ included in the highest interval. Empty partitions take no part in budget allocation.

For each candidate:

1. Calculate $F_c(1)$ for each nonempty partition.
2. Check $\sum_cF_{cr}(1)\le R_r$ for every resource.
3. If that check passes, assign budgets using Section 3.3.
4. Accept only if every resulting local multiplier in Section 3.4 satisfies $k_c\ge1$. Failure of either check requires another refinement.

Bisection preserves existing boundaries. A child partition's maximum share cannot exceed its parent's, so each user's first-subcycle task count can only stay the same or decrease. Total integer first-subcycle requirements are therefore componentwise nonincreasing under refinement. This does not make success of the upper-level budget allocator monotone.

Once accepted, keep the boundaries fixed during ordinary operation and global budget rebalancing; the highest interval extends upward for larger arrivals. Reconfiguration may change the boundaries or count. A stopping rule and failure policy for refinements that no longer separate distinct shares remain open. Section 4.4 gives a case where one task per user fits but this allocator fails.

### 3.3 Upper-level budget allocation

Treat the integer vectors $F_c(1)$ as upper-level demands. Weighted Extended PDRF uses the correction policy

```math
D_c=\max_r\frac{F_{cr}(1)}{R_r},
\qquad D^{\ast}=\max_cD_c,
\qquad w_c=\frac{D_c}{ds_c^{\ast}}.
```

Scale the vectors and compute the multiplier without flooring:

```math
\widehat F_{cr}=w_c\frac{D^{\ast}}{D_c}F_{cr}(1)
=\frac{D^{\ast}}{ds_c^{\ast}}F_{cr}(1),
\qquad
K=\min_{r:\,\sum_c\widehat F_{cr}>0}
\frac{R_r}{\sum_c\widehat F_{cr}}.
```

Set $H=KD^{\ast}$ and assign the base copy counts

```math
y_c=\left\lfloor Kw_c\frac{D^{\ast}}{D_c}\right\rfloor
=\left\lfloor\frac H{ds_c^{\ast}}\right\rfloor.
```

The extension makes one pass through the partitions, sorted in ascending order of allocated dominant share, granting at most one additional copy of $F_c(1)$ to each when it fits in every residual resource. Write $z_c\in\{0,1\}$ for the decision. The resulting budget is

```math
B_{cr}=(y_c+z_c)F_{cr}(1).
```

The weighted sorting key and tie rule remain to be settled. The bounds in Section 4 hold for any ordering of this single feasible additive pass. Its motivation is ordinary PDRF's minus-one-task discrepancy bound relative to DRF; an upper-level task is a whole partition vector, so this motivation does not itself prove an individual-user bound for the nested scheme.

### 3.4 Local allocation and acceptance check

For each assigned budget, use the same full PDRF calculation as in Section 1:

```math
k_c=\min_{r:S_{cr}>0}\frac{B_{cr}}{S_{cr}},
\qquad
h_c=k_cds_c^{\ast},
\qquad
p_i=\left\lfloor k_c\frac{ds_c^{\ast}}{ds_i}\right\rfloor.
```

Keep $k_c$ unrounded. Then $\sum_{i\in c}p_i d_{ir}\le k_cS_{cr}\le B_{cr}$. The service criterion is $k_c\ge1$, equivalently $B_{cr}\ge S_{cr}$ for every resource. Covering $F_c(1)$ alone need not satisfy it. An upper-level copy count cannot be used directly as the local multiplier.

After allocation, $p_i$ becomes the operational task count $g_i$ of Section 1. Local residual capacity $L_{cr}=B_{cr}-\sum_{i\in c}p_i d_{ir}$ serves as the arrival buffer.

### 3.5 Local events and global rebalancing

Each partition handles arrivals and departures by Section 1 and recomputes independently. Departures leave released resources within the partition. Its baseline budget persists until global rebalancing.

A newcomer remains in the designated interval. Routing the user to a higher interval can change future subcycle costs and give users with identical dominant shares different allocations.

Any capacity still in a shared residual pool may subsidize an arrival and remain with the receiving partition at its next local recomputation; that pool may shrink to zero. Ordinary departures do not reduce the partition's baseline. This auxiliary pool is not required for single-pool operation.

A global rebalance is triggered when the designated partition cannot serve a newcomer with at least one full subcycle after local recomputation, including any available subsidy. It redistributes the entire system capacity from scratch among the configured partitions using current demands, including the newcomer; it is not a sequence of transfers between donor and recipient partitions.

A newcomer above the global maximum raises the highest partition's pivot and can increase first-subcycle counts of incumbents. If that partition has more than one subcycle, try local recomputation. Direct global rebalance in the one-subcycle regime is a proposed shortcut, not a proof that local allocation must fail.

If configured partitions cannot obtain their minima, consider explicit reconfiguration. If $\sum_i d_{ir}>R_r$ for any resource, even one task per user is infeasible. Conversely, failure of the proposed partition allocator alone does not establish such a shortage.

For fixed memberships, first-subcycle aggregation and the PDRF arithmetic across partitions can take $O(nm)$ for $n$ users and $m$ resources. Sorting and the complete budget heuristic must be included when assessing the full rebalance cost. The computationally feasible frequency of rebalancing remains to be evaluated.

## 4. Fairness of the partitioned allocation

### 4.1 Scope and correction policy

Two claims must be distinguished. A hierarchical fairness argument specifies the guarantees among partitions under the chosen weights and within partitions among users. Those guarantees must be matched to the actual weighted and extended mechanisms before asserting a complete composite claim. They do not by themselves imply individual equivalence to unpartitioned DRF.

The complementary quantitative comparison uses discrepancy $p_i-g_i$, where $p_i$ is the nested allocation and $g_i$ is global greedy DRF on the same users and total capacities. Positive discrepancy is overallocation relative to DRF. This section uses $g_i$ only for that benchmark; elsewhere it denotes the operational allocation. The goal is a bounded discrepancy of useful magnitude, assessed alongside residual capacity's dynamic buffering role.

#### Why a correction policy is needed

Take one resource with capacity $100$, twenty users demanding $1$ unit per task, and one demanding $10$. The single partition's integer first subcycle costs $210$, so it fails. Bisection at dominant share $0.05$ separates the groups, with first-subcycle totals $F_a(1)=20$ and $F_b(1)=10$.

For illustration, unweighted upper-level PDRF scales these totals to $20$ and $20$, giving $K=2.5$. Flooring only the final upper-level task counts gives $y_a=2$ and $y_b=5$, hence budgets $40$ and $50$. Of the remaining $10$, an extra copy of $F_a(1)$ cannot fit, while one of $F_b(1)$ can. The one-pass extension gives final budgets $40$ and $60$.

Local PDRF gives two tasks per small-demand user and six to the large-demand user, with individual dominant shares $0.02$ and $0.60$. Both partitions pass the scaled-demand one-subcycle service check. This motivates the correction policy.

#### Continuous motivation

In a wholly continuous comparison, the subcycle vector is

```math
\widetilde F_{cr}=S_{cr}
=ds_c^{\ast}\sum_{i\in c}\frac{d_{ir}}{ds_i},
\qquad
\widetilde D_c=\max_r\frac{\widetilde F_{cr}}{R_r}.
```

Using $w_c=\widetilde D_c/ds_c^{\ast}$ makes the individual dominant-share targets agree across partitions, and resource saturation reproduces global continuous DRF. User count weights arise for a single resource, or when all users in a partition share some dominant resource. With complementary multi-resource demands, the correction also depends on demand composition.

The implemented discrete upper-level vector is $F_c(1)$, not $S_c$. The continuous identity therefore motivates the policy but does not establish equality for the discrete nested allocation.

### 4.2 Discrete discrepancy bounds

Fix a nonempty finite user set, a fixed partitioning, and finite positive resource capacities $R_r$. User $i$ has a nonzero, nonnegative integer demand vector $d_i$ and dominant share $ds_i=\max_r d_{ir}/R_r>0$. All shares are normalized by total system capacity. For partition $c$, write $ds_c^{\ast}=\max_{i\in c}ds_i$.

The benchmark $g_i$ is the task count produced by global greedy DRF starting from zero, selecting a user of minimum current allocated dominant share, and terminating immediately when that selected user's next task is infeasible. The nested task count is $p_i$. Ties may use any fixed rule. The discrepancy is $p_i-g_i$.

**Scaled demands and integer upper-level demands.** Define

```math
S_{cr}=\sum_{i\in c}\frac{ds_c^{\ast}}{ds_i}d_{ir},
\qquad
F_{cr}(1)=\sum_{i\in c}
\left\lfloor\frac{ds_c^{\ast}}{ds_i}\right\rfloor d_{ir}.
```

The upper-level demand is $F_c(1)$. Define its dominant share, the largest such share, and the correction policy by

```math
D_c=\max_r\frac{F_{cr}(1)}{R_r},
\qquad
D^{\ast}=\max_cD_c,
\qquad
w_c=\frac{D_c}{ds_c^{\ast}}.
```

The corrected scaled vector is

```math
\widehat F_{cr}=w_c\frac{D^{\ast}}{D_c}F_{cr}(1)
=\frac{D^{\ast}}{ds_c^{\ast}}F_{cr}(1).
```

Calculate $K=\min_{r:\,\sum_c\widehat F_{cr}>0}R_r/\sum_c\widehat F_{cr}$, without flooring $K$, and set $H=KD^{\ast}$. Upper-level final-task rounding gives

```math
y_c=\left\lfloor\frac{H}{ds_c^{\ast}}\right\rfloor.
```

A single additive heuristic pass grants at most one further copy of each partition's demand vector when it fits. Write $z_c\in\{0,1\}$ for its decision. The resulting budget is

```math
B_{cr}=(y_c+z_c)F_{cr}(1).
```

The bounds hold for any ordering of this feasible single pass. Sorting and tie choices affect the realized $z_c$.

**Exact local target and its interval.** Local PDRF computes

```math
k_c=\min_{r:S_{cr}>0}\frac{B_{cr}}{S_{cr}},
\qquad
h_c=k_cds_c^{\ast},
\qquad
p_i=\left\lfloor\frac{h_c}{ds_i}\right\rfloor.
```

Keep $k_c$ unrounded. The resulting integer allocations satisfy $\sum_{i\in c}p_i d_{ir}\le k_cS_{cr}\le B_{cr}$.

Define

```math
\alpha_c=\min_{r:S_{cr}>0}\frac{F_{cr}(1)}{S_{cr}}.
```

For $x\ge1$, put $n=\lfloor x\rfloor\ge1$. Since $x<n+1\le2n$, $x/2<\lfloor x\rfloor\le x$. Apply this with $x=ds_c^{\ast}/ds_i$, multiply by $d_{ir}$, and sum. For each demanded resource,

```math
\frac12 S_{cr}<F_{cr}(1)\le S_{cr}.
```

At least one positive demand makes the lower inequality strict. Thus $1/2<\alpha_c\le1$. This is a universal bound; the actual $\alpha_c$ is directly computable.

Substitution of $B_c$ gives exactly

```math
k_c=(y_c+z_c)\alpha_c,
\qquad
h_c=\alpha_cds_c^{\ast}(y_c+z_c).
```

From $H/ds_c^{\ast}-1<y_c\le H/ds_c^{\ast}$, define the endpoints

```math
a_c=\alpha_c[H+(z_c-1)ds_c^{\ast}],
\qquad
b_c=\alpha_c[H+z_cds_c^{\ast}].
```

Then

```math
a_c<h_c\le b_c.
```

These endpoints retain the realized heuristic decision and have width $\alpha_cds_c^{\ast}$.

Since $p_i=\lfloor h_c/ds_i\rfloor$ is nonnegative,

```math
\max\left(0,\left\lfloor\frac{a_c}{ds_i}\right\rfloor\right)
\le p_i
\le
\left\lfloor\frac{b_c}{ds_i}\right\rfloor.
```

The strict lower target inequality does not generally increase its floored endpoint by one. Two distinct real values can have the same floor.

**Bounding the actual discrete DRF allocation.** For this proof define the aggregate coefficients and two reference quantities

```math
T_r=\sum_c\frac{S_{cr}}{ds_c^{\ast}}
=\sum_i\frac{d_{ir}}{ds_i},
\qquad
h_0=\min_{r:T_r>0}\frac{R_r}{T_r},
\qquad
h_-=\min_{r:T_r>0}
\frac{R_r-\sum_i d_{ir}}{T_r}.
```

These are auxiliary arithmetic quantities. The comparison remains between integer allocations $p_i$ and $g_i$. Resources with $T_r=0$ have no demand and are omitted from these minima. The value $h_-$ may be negative.

At greedy DRF termination, write $\ell=\min_i g_i ds_i$. Then

```math
\ell\le g_i ds_i\le\ell+ds_i.
```

For a user receiving a task, its share immediately before its last assignment was a minimum and cannot exceed the final minimum $\ell$. Its last task raises the share by $ds_i$. Users receiving zero tasks also satisfy the inequality.

Feasibility implies, for each resource,

```math
\ell T_r
\le\sum_i(g_i ds_i)\frac{d_{ir}}{ds_i}
=\sum_i g_i d_{ir}
\le R_r.
```

Hence $\ell\le h_0$.

Let $j$ be the user selected when DRF terminates, and let $r$ be a blocking resource. Its current share is exactly $g_jds_j=\ell$. Splitting out that user's term gives

```math
\begin{aligned}
R_r
&<\sum_i g_i d_{ir}+d_{jr}\\
&=\ell\frac{d_{jr}}{ds_j}+d_{jr}
+\sum_{i\ne j}(g_i ds_i)\frac{d_{ir}}{ds_i}\\
&\le\ell T_r+\sum_i d_{ir}.
\end{aligned}
```

Therefore

```math
\ell>
\frac{R_r-\sum_i d_{ir}}{T_r}
\ge h_-.
```

Combining the estimates gives $h_-<g_i ds_i\le h_0+ds_i$. Since $g_i$ is a nonnegative integer,

```math
\max\left(0,\left\lfloor\frac{h_-}{ds_i}\right\rfloor+1\right)
\le g_i
\le
\left\lfloor\frac{h_0}{ds_i}\right\rfloor+1.
```

The strict inequality $g_i>h_-/ds_i$ justifies the added one in the lower endpoint.

For comparison with the global maximum share, $\sum_i d_{ir}\le ds^{\ast}T_r$ implies

```math
h_-\ge h_0-ds^{\ast}.
```

**Subtracting the integer bounds.** To bound $p_i-g_i$ from below, subtract the upper DRF endpoint from the lower nested endpoint. For the upper bound, subtract the lower DRF endpoint from the upper nested endpoint. This gives

```math
\boxed{
\begin{aligned}
p_i-g_i
&\ge
\max\left(0,\left\lfloor\frac{a_c}{ds_i}\right\rfloor\right)
-\left\lfloor\frac{h_0}{ds_i}\right\rfloor-1,\\[2mm]
p_i-g_i
&\le
\left\lfloor\frac{b_c}{ds_i}\right\rfloor
-\max\left(0,\left\lfloor\frac{h_-}{ds_i}\right\rfloor+1\right).
\end{aligned}
}
```

Both bounds are inclusive integers. They account for upper-level task rounding, the original correction policy, scaled-demand local PDRF with unrounded $k_c$, final user-task rounding, and the realized single-pass extension decision.

These bounds compare actual integer allocations. The auxiliary $h_0$ and $h_-$ are arithmetic reference quantities, not a replacement continuous benchmark. The bounds need not be tight or small in task units; the following examples show why useful parameter ranges still matter.

### 4.3 Verification and discrepancy examples

Exact-rational checks on 500 generated multi-resource cases verified the target interval and inclusive discrepancy endpoints against direct global greedy DRF, totaling 3,504 user-level comparisons. These checks cover algebraic states independently of the global service guarantee; the derivation supplies the general result.

#### Finite checks

Synthetic exact-rational checks indicate that the bounds can be loose. Empirical ranges are experiment-specific.

A finite exhaustive sweep considered one resource, user counts from two to five, nondecreasing task demands from 1 through 6, and integer capacities from the sum of demands through 40. This produced 11,746 settings. In 8,645 settings the scaled first subcycle fit without partitioning, so ordinary PDRF could operate directly on the full capacity. Of the remaining settings, 2,261 passed the nested initialization and 840 failed the upper-level allocation and service check even after distinct dominant shares were separated. The accepted partitioned settings contained 10,399 user allocations, with discrepancies from minus two through plus two and mean integer-bound width approximately 2.06 tasks. A separate exploratory sample of 1,500 two- or three-resource settings also checked both raw and weight-adjusted sorting conventions. These experiments provide finite evidence.

For all comparisons, greedy DRF selects minimum allocated dominant share, breaks ties by user index, and terminates when its selected user's next task is infeasible.

#### Families with growing task discrepancy

For integer $t\ge2$, take one resource with capacity $14t$ and demands $(1,1,2t,4t+1)$. The initial first-subcycle cost is $16t+3>14t$. The first bisection groups the first three users and leaves the fourth alone. Their first-subcycle totals are $6t$ and $4t+1$. Upper-level allocation and the single-pass extension give those same budgets, satisfying the local service checks. Nested allocations are $(2t,2t,1,1)$ and global greedy DRF allocations are $(3t,3t-1,2,1)$. Thus discrepancies are $(-t,1-t,-1,0)$. All final partition factors $\alpha_c$ equal one. Residual capacity is $4t-1$, approaching a fraction $2/7$ of the total. The first user's integer bound is $[-2t-1,\lfloor3t/2\rfloor]$.

For integer $t\ge1$, take capacity $30t$ and demands $(1,6t+1,12t)$. The initial partition fails. The first bisection fails the subsequent scaled-demand service check, and the next separates all three users. Nested allocations are $(10t+1,1,1)$ and global greedy DRF allocations are $(6t+2,1,1)$. The first user's discrepancy is $4t-1$, enclosed by $[-1,6t+1]$. Again $\alpha_c=1$ in the final partitions. Residual capacity is $2t-2$, approaching a fraction $1/15$.

These families demonstrate growing negative and positive task discrepancies for the current nested scheme. They are compatible with bounds depending on dominant-share ratios. Both families were checked under the two candidate sorting conventions.

### 4.4 Initialization limitation

With one resource of capacity 4 and demands $(1,3)$, one task per user fits. After splitting into singleton partitions, the weighted upper-level PDRF base allocation gives budgets 2 and 0. The residual of 2 cannot fund another copy of the second partition's demand 3. The single-pass extension therefore cannot supply its service minimum. Further refinement cannot separate singleton partitions. Failure of this procedure consequently does not establish a shortage of total resources.

The ordinary minus-one-task PDRF bound cannot be assumed to compose into an individual nested bound merely by treating an upper-level task as a subcycle. The intermediate DRF allocations need not reproduce global DRF. The discrete bounds above provide the established comparison; separate analysis of DRF at both levels can isolate nesting effects if a sharper comparison is needed.

## 5. Evaluation design

### 5.1 Workloads and comparison

Use the same demand and session trace for DPDRF and a baseline that recomputes fresh static PDRF at every event. Compare allocation behavior, resource utilization, recomputation costs, and task changes.

The analytical baseline is Poisson arrivals with independent exponential sessions. Use controlled synthetic integer demands with adjustable dominant-share spread, and trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating demand effects. To study session-duration variability, vary its distribution separately while holding its mean fixed; the exponential-session state equations do not automatically apply to these alternatives.

Minimum service and feasibility must be checked in each scenario. Report failures explicitly rather than interpreting failure of the proposed allocator as proof of total resource insufficiency.

### 5.2 Measures

- **Residual-buffer use.** Record the fraction of arrivals served at the current target without recomputation. A zero-task proposal is not successful service. In the optional partitioned model, distinguish local residual capacity from any shared subsidy.
- **Utilization.** For each resource, weight allocated capacity by its duration. The rolling-window measure is defined below. Static task-count agreement with DRF is not itself a measurement of unused resources.
- **Computation.** Record the frequency and runtime of full allocations. In the extension, distinguish local recomputations, global budget rebalances, and explicit boundary reconfiguration.
- **Task operations.** Count starts and stops separately. Initialization starts equal its full assignment. At each subsequent full recomputation, count $\sum_i|\Delta g_i|$, including the newcomer with old count zero. Report the mean per subsequent full recomputation, excluding initialization and operations caused directly by fitting arrivals or departures. If no subsequent full recomputation occurs, that mean is unavailable. Rates per unit time answer a separate question.

For a window of duration $W$ and observation time $t\ge W$,

```math
\bar u_r(t;W)
=1-\frac1{WB_r}\int_{t-W}^{t}L_r(s)\,ds.
```

Its expectation replaces $L_r(s)$ by $\mathbb E[L_r(s)]$. This requires state evolution including allocation resets. The formula assumes the pool budget is fixed throughout the window; use total capacity $R_r$ for system-wide evaluation. Long-run utilization in Section 2.7 is a separate stationary quantity.

The intended outcome is to identify regimes where buffering reduces computation and task changes at an acceptable utilization cost. Residual capacity may be useful even when it appears as underallocation in a static snapshot.

## 6. Research status and remaining work

### 6.1 Established specification and results

| Component | Current status |
|---|---|
| Single-pool event rules and minimum capacity | Specified; minimum service is an operating premise. |
| Fairness within an allocation interval | Derived from the common target and final-task rounding. |
| Time and utilization before a recomputation trigger | Finite first-event system and finite-expectation argument under the stated premises. |
| Buffered-arrival count | $A_{\mathrm{buf}}(S)=\lambda T(S)-1$. |
| Task operations at recomputation | Terminal costs and expectation equations specified, conditional on feasible terminal allocations or a defined failure policy. |
| Long-run measures | Formulas derived conditionally on sustained feasible operation and a stationary, ergodic recomputation sequence. |
| Partition extension | Preliminary initialization, budget, membership, and rebalance rules specified; limitations remain. |
| Nested allocation versus global DRF | Discrete discrepancy bounds derived and finite checks recorded; useful ranges and tightness remain open. |
| Complete hierarchical fairness | Not yet established for the exact weighted and extended scheme. |
| Temporal performance and rebalance budget | Not yet evaluated. |

### 6.2 Priority: complete the standalone dynamic model

1. **Resolve the operating scope.** State how the positive-service premise applies to arrivals and successive full allocations. Unrestricted Poisson populations in finite capacity do not automatically remain feasible indefinitely. Admission, waiting, capacity changes, or a finite-horizon scope are possible subjects for a decision, not adopted policies. Keep pre-trigger results separate from assertions requiring a feasible terminal allocation.
2. **Evaluate the interval equations.** Calculate fit probabilities, waiting times, accumulated utilization, and expected task changes. Establish useful dependence on demand spread, capacity, arrival rate, and session duration beyond the crude finiteness bound.
3. **Connect intervals where justified.** Determine the recomputation-state distribution $\nu$ after the sustained-operation specification is resolved, then evaluate the conditional long-run expressions. Do not substitute an average of interval utilization ratios for duration-weighted utilization.
4. **Validate dynamic benefits.** Compare the analytical quantities with event-driven simulations and fresh static PDRF on matched traces. Identify useful operating ranges and quantify computation and task-operation savings alongside utilization.

### 6.3 Deferred extension and complementary fairness work

Once the single-pool model is understood, assess whether partitioning justifies its additional complexity.

- Complete the refinement stopping rule and initialization failure handling. A successful one-task allocation need not be found by the current upper-level heuristic.
- Settle the weighted extension sorting key and tie rule. State the precise applicable guarantees at both levels before asserting hierarchical fairness.
- Evaluate local residual buffering and independent local recomputation under retained budgets. Assess any shared-pool subsidy and the proposed direct-rebalance shortcut.
- Include aggregation, sorting, budget allocation, and task changes in the cost of a complete global rebalance. Use that budget to assess a computationally feasible rebalance frequency. Boundary and partition-count changes remain explicit reconfiguration operations.
- Sharpen the nested-versus-global DRF comparison only where its benefit warrants the analytical cost. Separate nesting effects from correction weights and discrete PDRF approximation. Exact individual equivalence to unpartitioned DRF is not required.

The standalone model remains the primary deliverable under its explicit capacity assumption, even if the optional partition extension is later set aside.
