# Dynamic Precomputed Dominant Resource Fairness

## Purpose and scope

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. A fitting arrival receives the allocation implied by the current target without changing incumbent allocations; departures replenish the buffer. A full allocation is recomputed when the newcomer cannot be served at that target. The intended benefit is fewer recomputations and fewer task starts and stops at an acceptable utilization cost.

The standalone model operates a single resource pool from a valid initialization until the first full PDRF recomputation that cannot guarantee at least one task per active user. This stopping rule completes its analytical scope without a stationary regime or a policy after failure. The same local operation can be used within logical partitions. Partitioning remains an optional, preliminary extension for addressing the service-capacity requirement.

Fairness is evaluated within each allocation interval. The model does not provide compensation for past allocations across full recomputations. Dynamic performance is compared with fresh static PDRF on the same event trace. For the partitioned extension, fairness at the two levels and discrepancy from unpartitioned DRF are complementary arguments; individual equivalence to unpartitioned DRF is not required.

## Document structure

1. Single-pool operation and service assumption.
2. Stochastic analysis up to the first service-guarantee failure.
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

Initialization must satisfy $k\ge1$. At a later full recomputation, failure of this condition is the stopping event defined in Section 2.7. Since the pivot's allocation is $\lfloor k\rfloor$, $k\ge1$ is equivalent to every user receiving at least one task from this full PDRF allocation. A failed check does not imply that one task per user is physically infeasible under a different allocation rule.

### 1.3 Event rules

1. **Initialization.** Run a full PDRF allocation for the initial nonempty set. Store $h$, the current task counts, and the residual vector. If the system begins empty with no target, initialize at its first arrival.
2. **Arrival.** For newcomer $i$, calculate $\lfloor h/ds_i\rfloor$. If this count is positive and its resource demand fits $L_r$ for every $r$, assign it and keep the incumbent counts and $h$.
3. **Recomputation.** If the newcomer cannot be served by that rule, calculate full PDRF for the enlarged user set. If $k\ge1$, apply the allocation and replace $h$ and the task counts. If $k<1$, record the first service-guarantee failure and stop observation without applying that allocation. No rejection, waiting, or capacity-expansion policy after failure is needed for this stopped model.
4. **Departure.** Remove the user and return all their allocated resources to the pool. Keep the incumbent counts and $h$, retaining the target even if the pool temporarily empties.

Apply a full recomputation through $\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}$, with the newcomer's old count equal to zero. Release decreases before starting increases. Tasks retained by incumbents can continue undisturbed in the pooled-capacity model.

### 1.4 Fairness within an allocation interval

Until the next full recomputation, the event rules preserve $g_i=\lfloor h/ds_i\rfloor$. Therefore, with $q_i=g_i ds_i$,

```math
h-ds_i<q_i\le h.
```

Each active user is less than one of their own tasks' dominant share behind the largest currently allocated dominant share. The target may change at each full allocation; this statement does not compare cumulative service across intervals.

## 2. Single-pool stochastic analysis

This analysis holds $B_r$ fixed and uses the share definition in Section 1. For the standalone system, set $B_r=R_r$. It first describes intervals ending at the next recomputation attempt, then connects successful attempts until the first service-guarantee failure. Time zero is a valid post-initialization state; initialization costs are recorded separately.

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

A newcomer is served without recomputation only when the proposed count is positive and fits every residual resource. Define the deterministic fit set and its probability by

```math
A(h,L)=\{d\in\mathcal D:
g(d;h)\ge1,\ g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```

If positive service for newcomers at this target is already supplied by placement, the count condition is redundant and the fit set reduces to the capacity-only expression. It introduces no separate probability factor. Including the operational zero-task fallback makes the stopped single-pool analysis valid for the full demand support when $h$ changes.

Let $S^{+d}$ denote the state after a fitting arrival of type $d$, which subtracts $g(d;h)d_r$ from residual capacity, and let $S^{-i}$ denote the state after user $i$ departs, which adds $g_i d_{ir}$. Both retain $h$. Every arrival outside $A(h,L)$ triggers a full recomputation attempt.

#### Finite state representation

The demand types present initially and possible during operation form a finite set. Initial types outside $\mathcal D$, if any, can be included with zero arrival probability. All active users have positive task counts before stopping.

Let $n_d$ be the active user count of type $d$. At a fixed target,

```math
L_r=B_r-\sum_d n_d g(d;h)d_r.
```

Independent exponential sessions give type $d$ departures rate $n_d\delta$. Fitting type $d$ arrivals have rate $\lambda\pi(d)$. Identical users need no individual identities for this analysis. Grouping is an analytical simplification and adds no requirement to the implementation.

Every active user holds a positive integer amount of at least one resource, so

```math
\sum_d n_d\le N,
\qquad N=\left\lfloor\sum_r B_r\right\rfloor.
```

This crude bound uses the chosen integer resource units. Finite demand support and bounded counts give finitely many feasible states at fixed $h$. Successful recomputations also draw $h$ from a finite set: each target is a deterministic function of one of finitely many bounded demand compositions. Retaining these targets between attempts, including when the pool empties, gives a finite state space for the entire stopped process. Its size may nevertheless make exhaustive numerical solution expensive.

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

### 2.5 Time and accumulated utilization until the next attempt

Let $\theta$ be the random time from the current state $S$ until the arrival triggering the next full recomputation attempt, whether that attempt succeeds or fails. Define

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

An arrival triggering a recomputation attempt ends the interval and has zero continuation time. These equations retain demand composition because different departing users release different resource vectors; grouping identical types is sufficient under the exponential-session model.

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

### 2.6 Successful attempts, failed attempts, and task changes

For each arrival outside $A(h,L)$, calculate the full PDRF multiplier for the enlarged active set. Split these demand types into

```math
\mathcal C(S)=\{d\notin A(h,L):k(S,d)\ge1\},
\qquad
\mathcal F(S)=\{d\notin A(h,L):k(S,d)<1\}.
```

Here $k(S,d)$ uses the Section 1.2 formula on current users plus newcomer $d$. These three sets partition the arrival support. For $d\in\mathcal C(S)$, let $\Phi(S,d)$ be the state after applying that successful full allocation. For $d\in\mathcal F(S)$, the process stops without applying it.

For a successful attempt, let $g_i$ and $g_i'$ be incumbent task counts before and after recomputation, and let $g_{\mathrm{new}}'$ be the newcomer's new count. With $[x]_+=\max(x,0)$, define

```math
C_+(S,d)=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}[g_i'-g_i]_+,
\qquad
C_-(S,d)=\sum_{i\text{ incumbent}}[g_i-g_i']_+.
```

The total applied task operations are

```math
C_+(S,d)+C_-(S,d)
=g_{\mathrm{new}}'
+\sum_{i\text{ incumbent}}|g_i'-g_i|.
```

Retained tasks contribute zero operations. Release decreases before applying increases. The failing attempt incurs no applied task changes in this stopped model; the computation used to detect failure is still counted as an attempt. No shutdown operations after the stopping event are included.

Let $V_\pm(S)$ be the expected applied starts or stops at the next attempt, counting zero if that attempt fails. Then

```math
V_\pm(S)=
\frac{
\lambda\sum_{d\in A(h,L)}\pi(d)V_\pm(S^{+d})
+\delta\sum_{i=1}^{n}V_\pm(S^{-i})
+\lambda\sum_{d\in\mathcal C(S)}\pi(d)C_\pm(S,d)
}{\lambda+n\delta}.
```

These are unconditional expectations with a zero terminal cost at failure, not expectations conditioned on successful recomputation. Operations at fitting arrivals, ordinary departures, and initialization are excluded. Section 2.8 accumulates the costs across all successful recomputations before failure.

### 2.7 First service-guarantee failure and finite lifetime

Start at time zero from a valid initialized state $S_0$. Let $X(t)$ be the state while the system operates, and let $\dagger$ denote an absorbing failure state. Define

```math
\zeta=\inf\{t>0:
\text{an arrival at }t\text{ belongs to }\mathcal F(X(t^-))\}.
```

The standalone model observes the process on $[0,\zeta)$. Failure is specific to this allocation scheme: the attempted full PDRF allocation has $k<1$, so at least its pivot would receive zero tasks. It need not imply physical infeasibility of one task per user under another allocation.

Failure is checked at full recomputation attempts. A buffer-served arrival is not followed by an additional hypothetical static-PDRF test. It already receives positive feasible service under the retained target. A simple residual-fit miss is therefore not itself failure.

If initialization fails, the run has lifetime zero and no valid initial state for the recurrences below. Otherwise its allocation is the starting state, and initialization costs are excluded from lifetime recomputation statistics. No resource expansion, rejection, waiting, or restart after failure is part of this model.

#### Absorption occurs almost surely with finite mean

The population before failure is bounded by $N$ from Section 2.3. Whatever allocations are recomputed along the way, $N+1$ consecutive arrivals with no departures must force failure: that many additional positive-service users cannot fit in finite capacity. A fitting arrival or a successful full allocation cannot admit more than $N$ users.

At each live state the next event is an arrival with probability at least $a=\lambda/(\lambda+N\delta)$. Hence the same event-block argument as in Section 2.5 applies across successful recomputations. With $\varepsilon=a^{N+1}$,

```math
\Pr_S(\zeta<\infty)=1,
\qquad
\frac1\lambda\le
\mathcal T(S):=\mathbb E_S[\zeta]
\le\frac{N+1}{\lambda\varepsilon}<\infty.
```

Here the clock starts from state $S$. The bound is conservative and proves finiteness rather than estimating useful reliability. The argument does not require independence between successive blocks; the uniform conditional probability is sufficient.

#### Failure-time equations

Define the successful arrival transition by

```math
\Psi(S,d)=
\begin{cases}
S^{+d},&d\in A(h,L),\\
\Phi(S,d),&d\in\mathcal C(S).
\end{cases}
```

The remaining expected lifetime satisfies

```math
\boxed{
\mathcal T(S)=
\frac{
1+\lambda\sum_{d\notin\mathcal F(S)}
\pi(d)\mathcal T(\Psi(S,d))
+\delta\sum_{i=1}^{n}\mathcal T(S^{-i})
}{\lambda+n\delta},
\qquad \mathcal T(\dagger)=0.
}
```

The failed arrival ends the run with no continuation. A successful recomputation changes the target through $\Phi$ and continues the run. This distinguishes $\mathcal T$ from the single-interval quantity $T$.

For the second moment $\mathcal T_2(S)=\mathbb E_S[\zeta^2]$,

```math
(\lambda+n\delta)\mathcal T_2(S)
=
2\mathcal T(S)
+\lambda\sum_{d\notin\mathcal F(S)}
\pi(d)\mathcal T_2(\Psi(S,d))
+\delta\sum_{i=1}^{n}\mathcal T_2(S^{-i}),
```

with $\mathcal T_2(\dagger)=0$ and variance $\mathcal T_2(S)-\mathcal T(S)^2$.

#### Survival distribution and generator

Enumerate the finitely many reachable live states. Let $G$ be their transient continuous-time generator. Its diagonal is $G_{SS}=-(\lambda+n(S)\delta)$; each fitting or successfully recomputed arrival adds rate $\lambda\pi(d)$ to its destination, and each departure adds rate $\delta$ to its destination. Rates sharing a destination are summed. Transitions to failure are omitted from this live-state matrix, giving

```math
\sum_{S'}G_{SS'}=-b(S),
\qquad
b(S)=\lambda\sum_{d\in\mathcal F(S)}\pi(d).
```

Let $\mathbf1$ be the column vector of ones and $e_S$ the row vector selecting initial state $S$. Then

```math
s_S(t):=\Pr_S(\zeta>t)=e_S e^{Gt}\mathbf1,
\qquad
\Pr_S(\zeta\le t)=1-s_S(t).
```

The failure-time density is $e_S e^{Gt}b$. Absorption from every reachable live state makes $-G$ invertible, so the unique finite moment solutions are

```math
\mathcal T=(-G)^{-1}\mathbf1,
\qquad
\mathcal T_2=2(-G)^{-2}\mathbf1.
```

These are exact finite-system descriptions, not assertions that enumerating or inverting the full state system is computationally practical. No stationary distribution is required.

### 2.8 Utilization, event counts, and operations before failure

The accumulated utilization over the whole operating lifetime is

```math
\mathcal Q_r(S)=
\mathbb E_S\!\left[\int_0^\zeta
u_r(X(s))\,ds\right],
\qquad
u_r(S)=1-\frac{L_r(S)}{B_r}.
```

Its first-event equation replaces the numerator's constant $1$ in the lifetime equation by $u_r(S)$. In vector form,

```math
(-G)\mathcal Q_r=u_r,
\qquad
0\le\mathcal Q_r(S)\le\mathcal T(S).
```

For a finite observation horizon $t$, expected observed duration and accumulated utilization are

```math
D_S(t)=\mathbb E_S[\min(\zeta,t)]
=\int_0^t e_S e^{Gs}\mathbf1\,ds,
\qquad
Y_{r,S}(t)=
\mathbb E_S\!\left[\int_0^{\min(\zeta,t)}
u_r(X(s))\,ds\right]
=\int_0^t e_S e^{Gs}u_r\,ds.
```

The ratio $Y_{r,S}(t)/D_S(t)$ describes utilization pooled by observed duration across independent runs from $S$. For whole lifetimes the corresponding ratio is $\mathcal Q_r(S)/\mathcal T(S)$. Neither ratio is the expected per-run random utilization average. Runs ending early contribute only their actual pre-failure duration; no post-failure idle capacity is added.

#### Counts and task operations

Let $\mathcal N(S)$ be the expected number of successful full recomputations before failure, excluding initialization. Let $\mathcal A_{\mathrm{buf}}(S)$ be the expected number of arrivals served without recomputation. Let $\mathcal V_\pm(S)$ be expected task starts or stops applied at successful full recomputations over the entire lifetime. Then

```math
(-G)\mathcal N=r_{\mathrm{succ}},
\qquad
r_{\mathrm{succ}}(S)=
\lambda\sum_{d\in\mathcal C(S)}\pi(d),
```

```math
(-G)\mathcal A_{\mathrm{buf}}=r_{\mathrm{buf}},
\qquad
r_{\mathrm{buf}}(S)=\lambda p(h,L),
```

```math
(-G)\mathcal V_\pm=r_\pm,
\qquad
r_\pm(S)=
\lambda\sum_{d\in\mathcal C(S)}
\pi(d)C_\pm(S,d).
```

Every run has exactly one final failed attempt. The expected number of full attempts is therefore $\mathcal N(S)+1$. The Poisson stopping identity also gives

```math
\boxed{
\mathcal A_{\mathrm{buf}}(S)+\mathcal N(S)+1
=\lambda\mathcal T(S).
}
```

Thus expected buffer-served arrivals, successful recomputations, and the single failed arrival account for all arrivals over the lifetime. The final failing newcomer is observed but receives no allocation.

Across independent runs from the same initial state, the pooled mean applied task operations per successful recomputation is

```math
\frac{\mathcal V_+(S)+\mathcal V_-(S)}
{\mathcal N(S)}
\quad\text{when }\mathcal N(S)>0.
```

The pooled operation rate per observed time is $(\mathcal V_++\mathcal V_-)/\mathcal T$. Successful and attempted full-recomputation rates are respectively $\mathcal N/\mathcal T$ and $(\mathcal N+1)/\mathcal T$. These are finite-lifetime pooled rates, not stationary rates or averages of individual-run ratios. A run with no successful recomputation has no per-success operation mean.

Actual computation can be included as an event cost. If $c_{\mathrm{comp}}(S,d)$ is the cost of a full attempt, use the reward rate $\lambda\sum_{d\notin A(h,L)}\pi(d)c_{\mathrm{comp}}(S,d)$ in the same linear system. This includes the final failed attempt. Such costs do not advance the stochastic clock unless a separate model of execution delays is introduced.

### 2.9 Frequencies of recomputation states without stationarity

The first-failure scope replaces the previous conditional stationary-regime analysis. Let $\mathcal E$ be the reachable states immediately after initialization or a successful full recomputation. Define $P(S,S')$ as the probability that the next attempt succeeds and produces $S'$, starting from $S\in\mathcal E$. Let $q(S)$ be the probability that this next attempt fails. Then

```math
\sum_{S'\in\mathcal E}P(S,S')=1-q(S).
```

For a fixed destination $S'$, its probability $J_{S'}(x)$ from an intermediate state $x$ solves

```math
J_{S'}(x)=
\frac{
\lambda\sum_{d\in A(h,L)}\pi(d)J_{S'}(x^{+d})
+\delta\sum_{i=1}^{n(x)}J_{S'}(x^{-i})
+\lambda\sum_{d\in\mathcal C(x)}
\pi(d)\mathbf1_{\{\Phi(x,d)=S'\}}
}{\lambda+n(x)\delta},
\qquad
P(S,S')=J_{S'}(S).
```

Failure contributes no successful destination. A stationary live-state equation $\nu=\nu P$ would require $\sum_S\nu(S)q(S)=0$. Since every reachable live state is eventually absorbed, no normalized stationary distribution exists on these states. The stopped model instead uses expected visits before failure.

For an initial row distribution $\eta$ on $\mathcal E$, let $\omega(S)$ be the expected number of intervals starting at $S$, including the initial interval and the last interval ending in failure. Then

```math
\omega=\eta+\omega P,
\qquad
\omega=\eta(I-P)^{-1}.
```

Absorption with finite mean lifetime makes the expected number of attempts finite, so this inverse is well defined on the reachable post-allocation states. The weights $\omega$ are expected visit counts, not probabilities, and need not sum to one.

The interval quantities from Sections 2.5 and 2.6 combine exactly as

```math
\mathbb E_\eta[\zeta]=\sum_S\omega(S)T(S),
\qquad
\mathbb E_\eta\!\left[\int_0^\zeta u_r(X(s))\,ds\right]
=\sum_S\omega(S)Q_r(S),
```

```math
\mathbb E_\eta[\text{task operations at successful full recomputations}]
=\sum_S\omega(S)[V_+(S)+V_-(S)],
```

```math
\mathbb E_\eta[\text{full attempts}]=\sum_S\omega(S),
\qquad
\mathbb E_\eta[\text{successful full recomputations}]
=\sum_S\omega(S)-1.
```

A normalized $\omega/\sum_S\omega(S)$ can describe pooled interval-start frequencies over repeated stopped runs, but is not a stationary distribution of the operating process. No failure outcomes are discarded or renormalized away.

### 2.10 Rolling utilization on surviving windows

For a window of duration $W$ completed at time $t\ge W$ before failure,

```math
\bar u_r(t;W)=
\frac1W\int_{t-W}^t u_r(X(s))\,ds
=1-\frac1{WB_r}\int_{t-W}^t L_r(s)\,ds,
\qquad t<\zeta.
```

This is defined on each operating trajectory without stationarity. For its expectation among runs surviving to the window endpoint, let $\mathrm{diag}(u_r)$ be the diagonal matrix of live-state utilization values. Then

```math
\boxed{
\mathbb E_S[\bar u_r(t;W)\mid\zeta>t]
=
\frac{
\displaystyle\int_{t-W}^t
e_S e^{Gs}\mathrm{diag}(u_r)
e^{G(t-s)}\mathbf1\,ds
}{
W\,s_S(t)
}.
}
```

The integrand first reaches the state at time $s$, weights its utilization, and then requires survival from $s$ to $t$. This is explicit conditioning of a measurement on a completed pre-failure window; it does not alter the arrival process or restart failed runs. Report survival probability $s_S(t)$ alongside this conditional utilization, since the surviving runs can be a selected subset.

For unconditional stopped-horizon utilization, use $Y_{r,S}(t)$ and $D_S(t)$ from Section 2.8. Replacing a conditional residual expectation by an unconditional one would mix different observation conventions.


## 3. Optional partitioning and global capacity allocation

This is a preliminary extension. It seeks budgets that support at least one full local subcycle in each nonempty partition. A local service-guarantee failure that ends the fixed-pool standalone model can instead trigger global rebalancing here. That response is outside the stopped standalone analysis. The number and boundaries of partitions are system parameters chosen at initialization and revisited only through explicit reconfiguration.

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

### 5.1 Workloads and observation scope

Use the same demand and session trace for DPDRF and a baseline that recomputes fresh static PDRF at every event. Each algorithm is observed from valid initialization until its own first service-guarantee failure. Compare lifetimes separately. For utilization, computation, and allocation comparisons on a common trace, also use a common observation horizon ending at the earliest of the two failure times and any prescribed experiment end. Buffering and fresh recomputation need not fail at the same arrival.

The analytical model uses Poisson arrivals and independent exponential sessions. Use controlled synthetic integer demands with adjustable dominant-share spread, and trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating demand effects. To study session-duration variability, vary its distribution separately while holding the mean fixed; the exponential-session state equations do not automatically apply to those alternatives.

Specify the valid initial state or initial-state distribution. Runs with failed initialization have lifetime zero and should be reported separately from runs initialized successfully. An externally imposed experiment end censors a still-operating run; it is not a service-guarantee failure.

Numerical evaluation has not yet been carried out for the stopped model. The finite systems in Section 2 specify exact analytical targets for small instances; simulation may be necessary when enumerating states is too expensive.

### 5.2 Measures and averaging conventions

- **Lifetime and survival.** Estimate first service-guarantee failure time, its mean and variance, and survival probability at observation horizons. A failed PDRF guarantee does not necessarily imply physical infeasibility of positive service under another rule.
- **Residual-buffer use.** Record arrivals served at the current target without recomputation. A zero-task proposal is not successful service. In the partitioned extension, distinguish local residual capacity from any shared subsidy.
- **Utilization.** Weight allocated capacity by duration. Record rolling windows completed before failure; if averaging only over surviving runs, also report survival probability. Pooled stopped-duration utilization and mean per-run utilization are distinct statistics.
- **Computation.** Count successful full recomputations and total full attempts separately. The latter includes the final failed attempt. Record their computation times. Initialization is separate. In the extension, distinguish local recomputations, global budget rebalances, and explicit boundary reconfiguration.
- **Task operations.** Count starts and stops separately. Initialization starts equal its full assignment. At each successful subsequent full recomputation, count $\sum_i|\Delta g_i|$, including the newcomer with old count zero. Exclude operations caused directly by fitting arrivals or departures from this per-recomputation measure. The failed allocation is not applied, and post-failure shutdown operations are outside scope. A run with no successful subsequent recomputation has no per-success mean.

For aggregation across runs, divide total accumulated utilization by total observed operating duration. Divide total recomputation task operations by the total number of successful subsequent recomputations for the pooled per-success mean. Neither pooled statistic is generally the arithmetic mean of the corresponding per-run ratios.

The identity $\mathcal A_{\mathrm{buf}}+\mathcal N+1=\lambda\mathcal T$ is an analytical check on lifetime arrival accounting. Static task-count agreement with DRF is not itself a measurement of unused resources.

The intended outcome is to identify operating regimes where buffering reduces computation and task changes at an acceptable utilization cost and to characterize how long the service guarantee lasts. Residual capacity can be useful even when it appears as underallocation in a static snapshot. The formulas in Section 2 assume a fixed pool budget; use total capacity $R_r$ for system-wide evaluation.

## 6. Research status and remaining work

### 6.1 Standalone analytical model

The standalone model is specified from valid initialization to first service-guarantee failure. No stationary distribution, admission policy, or post-failure recovery policy is required for this scope.

| Component | Current status |
|---|---|
| Single-pool event rules | Defined, including zero-task arrival fallback and retention of the target after departures. |
| Service guarantee | Successful full PDRF requires $k\ge1$; the first attempted recomputation with $k<1$ stops observation. |
| Fairness within an allocation interval | Derived from the common target and final-task rounding. |
| State description | Finite demand-count and target state space before failure. |
| Single-interval quantities | First-event equations for waiting time, accumulated utilization, and terminal task changes. |
| Time to first failure | Almost-sure finite lifetime, finite mean bound, survival distribution, and first two moment equations derived. |
| Lifetime performance | Expected utilization, buffered arrivals, successful and failed attempts, and applied task operations specified by finite linear systems. |
| Recomputation-state frequencies | Expected pre-failure visits replace stationary frequencies; interval aggregation formulas derived. |
| Rolling utilization | Pathwise pre-failure definition and survivor-conditioned expectation derived. |
| Numerical performance | Not yet evaluated; closed-form state enumeration need not be computationally practical. |

The analytical specification and finite-system characterization are complete for the stated stochastic model. They do not establish that buffering provides a practically useful advantage; that requires numerical evaluation and validation.

### 6.2 Next step: numerical evaluation and validation

1. Choose valid initial states, capacities, demand parameters, arrival rates, and mean session durations.
2. Evaluate small finite systems and compare their survival, lifetime rewards, interval quantities, and expected recomputation visits. Check event accounting and averaging conventions.
3. Validate with event-driven simulation on matched traces. Report failure times and censoring, completed rolling windows, recomputation costs, and task-operation totals.
4. Explore useful dependence on dominant-share spread, capacity, arrival rate, and session duration. Compare with fresh static PDRF both over common observation horizons and through separate lifetime results.

No numerical results are claimed by the derivations. Externally observed execution delays are cost measurements; incorporating them into arrival and departure evolution would require an additional timing model.

### 6.3 Deferred partition extension and fairness work

The partitioned scheme remains preliminary, with discrete nested-versus-global DRF bounds and finite checks recorded in Section 4. Its complete hierarchical fairness guarantee and practical rebalance budget remain open.

After the standalone evaluation, assess whether this extension justifies its additional complexity:

- Complete the refinement stopping rule and initialization failure handling. A successful one-task allocation need not be found by the current upper-level heuristic.
- Settle the weighted extension sorting key and tie rule. State the precise applicable guarantees at both levels before asserting hierarchical fairness.
- Evaluate local residual buffering and independent recomputation under retained budgets, any shared-pool subsidy, and the proposed direct-rebalance shortcut.
- Include aggregation, sorting, budget allocation, and applied task changes in the cost of a complete global rebalance. Use that budget to assess feasible frequency. Boundary and partition-count changes remain explicit reconfiguration operations.
- Sharpen the nested-versus-global DRF comparison only where its benefit warrants the analytical cost. Separate nesting effects from correction weights and discrete PDRF approximation. Exact individual equivalence to unpartitioned DRF is not required.

The stopped single-pool model remains the primary deliverable even if the optional partition extension is later set aside.
