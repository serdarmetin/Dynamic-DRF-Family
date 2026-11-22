# Dynamic Precomputed Dominant Resource Fairness

## Purpose and scope

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. A fitting arrival receives the allocation implied by the current target without changing incumbent allocations; departures replenish the buffer. A full allocation is recomputed when the newcomer cannot be served at that target. The intended benefit is fewer recomputations and fewer task starts and stops at an acceptable utilization cost.

The system operates from valid initialization until the first full PDRF recomputation that cannot guarantee at least one task per active user. This is a stopped transient model; no stationary-distribution assumption or policy after failure is needed.

Fairness is evaluated within each allocation interval. The model does not provide compensation for past allocations across full recomputations. Dynamic performance is compared with fresh static PDRF on the same event trace.

Hierarchical partitioning and dynamic allocation of pool capacities are developed separately in [HPDRF](https://github.com/serdarmetin/Hierarchical-Precomputed-Dominant-Resource-Fairness/blob/main/HPDRF-model.md). They are not prerequisites for this study.

## Document structure

1. Operation and service guarantee.
2. Stochastic analysis up to the first service-guarantee failure.
3. Evaluation design.
4. Research status and remaining work.

## 1. Operation and service guarantee

### 1.1 Resources, users, and sessions

There are $m$ resource types with fixed total capacities $R_r>0$. Write $B_r$ for the fixed pool capacities used in the analysis; this study has $B_r=R_r$.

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

## 2. Stochastic analysis

This analysis holds $B_r$ fixed and uses the share definition in Section 1. Here $B_r=R_r$. It first describes intervals ending at the next recomputation attempt, then connects successful attempts until the first service-guarantee failure. Time zero is a valid post-initialization state; initialization costs are recorded separately.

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

If positive service for newcomers at this target is already supplied by placement, the count condition is redundant and the fit set reduces to the capacity-only expression. It introduces no separate probability factor. Including the operational zero-task fallback makes the stopped-process analysis valid for the full demand support when $h$ changes.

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

The model observes the process on $[0,\zeta)$. Failure is specific to this allocation scheme: the attempted full PDRF allocation has $k<1$, so at least its pivot would receive zero tasks. It need not imply physical infeasibility of one task per user under another allocation.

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

These are exact finite-system descriptions; enumerating or inverting the full state system need not be computationally practical.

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

The pooled operation rate per observed time is $(\mathcal V_++\mathcal V_-)/\mathcal T$. Successful and attempted full-recomputation rates are respectively $\mathcal N/\mathcal T$ and $(\mathcal N+1)/\mathcal T$. These are finite-lifetime pooled rates rather than averages of individual-run ratios. A run with no successful recomputation has no per-success operation mean.

Actual computation can be included as an event cost. If $c_{\mathrm{comp}}(S,d)$ is the cost of a full attempt, use the reward rate $\lambda\sum_{d\notin A(h,L)}\pi(d)c_{\mathrm{comp}}(S,d)$ in the same linear system. This includes the final failed attempt. Such costs do not advance the stochastic clock unless a separate model of execution delays is introduced.

### 2.9 Combining allocation intervals through expected visits

Let $\mathcal E$ be the reachable states immediately after initialization or a successful full recomputation. Define $P(S,S')$ as the probability that the next attempt succeeds and produces $S'$, starting from $S\in\mathcal E$. Let $q(S)$ be the probability that this next attempt fails. Then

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

Failure ends the sequence of allocation intervals and contributes no successful destination. Expected visits before failure supply the weights for combining intervals.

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

### 2.10 Rolling utilization on surviving windows

For a window of duration $W$ completed at time $t\ge W$ before failure,

```math
\bar u_r(t;W)=
\frac1W\int_{t-W}^t u_r(X(s))\,ds
=1-\frac1{WB_r}\int_{t-W}^t L_r(s)\,ds,
\qquad t<\zeta.
```

For its expectation among runs surviving to the window endpoint, let $\mathrm{diag}(u_r)$ be the diagonal matrix of live-state utilization values. Then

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


## 3. Evaluation design

### 3.1 Workloads and observation scope

Use the same demand and session trace for DPDRF and a baseline that recomputes fresh static PDRF at every event. Each algorithm is observed from valid initialization until its own first service-guarantee failure. Compare lifetimes separately. For utilization, computation, and allocation comparisons on a common trace, also use a common observation horizon ending at the earliest of the two failure times and any prescribed experiment end. Buffering and fresh recomputation need not fail at the same arrival.

The analytical model uses Poisson arrivals and independent exponential sessions. Use controlled synthetic integer demands with adjustable dominant-share spread, and trace-derived demands where suitable. Hold arrival rate and mean session duration fixed when isolating demand effects. To study session-duration variability, vary its distribution separately while holding the mean fixed; the exponential-session state equations do not automatically apply to those alternatives.

Specify the valid initial state or initial-state distribution. Runs with failed initialization have lifetime zero and should be reported separately from runs initialized successfully. An externally imposed experiment end censors a still-operating run; it is not a service-guarantee failure.

Initial static and dynamic pilots are recorded in Sections 3.3 and 3.4. Broader numerical evaluation and comparison with the analytical state equations remain to be carried out. The finite systems in Section 2 specify exact analytical targets for small instances; simulation may be necessary when enumerating states is too expensive.

### 3.2 Measures and averaging conventions

- **Lifetime and survival.** Estimate first service-guarantee failure time, its mean and variance, and survival probability at observation horizons. A failed PDRF guarantee does not necessarily imply physical infeasibility of positive service under another rule.
- **Residual-buffer use.** Record arrivals served at the current target without recomputation. A zero-task proposal is not successful service.
- **Utilization.** Weight allocated capacity by duration. Record rolling windows completed before failure; if averaging only over surviving runs, also report survival probability. Pooled stopped-duration utilization and mean per-run utilization are distinct statistics.
- **Computation.** Count successful full recomputations and total full attempts separately. The latter includes the final failed attempt. Record their computation times. Initialization is separate.
- **Task operations.** Count starts and stops separately. Initialization starts equal its full assignment. At each successful subsequent full recomputation, count $\sum_i|\Delta g_i|$, including the newcomer with old count zero. Exclude operations caused directly by fitting arrivals or departures from this per-recomputation measure. The failed allocation is not applied, and post-failure shutdown operations are outside scope. A run with no successful subsequent recomputation has no per-success mean.

For aggregation across runs, divide total accumulated utilization by total observed operating duration. Divide total recomputation task operations by the total number of successful subsequent recomputations for the pooled per-success mean. Neither pooled statistic is generally the arithmetic mean of the corresponding per-run ratios.

The identity $\mathcal A_{\mathrm{buf}}+\mathcal N+1=\lambda\mathcal T$ is an analytical check on lifetime arrival accounting. Static task-count agreement with DRF is not itself a measurement of unused resources.

The intended outcome is to identify operating regimes where buffering reduces computation and task changes at an acceptable utilization cost and to characterize how long the service guarantee lasts. Residual capacity can be useful even when it appears as underallocation in a static snapshot. The formulas in Section 2 use fixed capacities $B_r=R_r$.

### 3.3 Numerical sequence and first static pilot

The numerical experiments use two resources. Demands are generated first, then the capacity ratio is calibrated by iterative bisection to match the ratio of aggregate normalized demands. A common capacity multiplier controls the initial subcycle count without changing the dominant-share ratios.

The first experiment holds one 200-user demand set fixed and maps capacity to the resulting two-resource residual buffer over $1\le k\le2$. It samples 1,001 settings, compares $k=1.001$ and $k=1.999$, and enumerates exact task-count thresholds. The pivot has one task below $k=2$ and two at the right endpoint. All floors are applied after scaling user ratios.

The code, raw demands, capacities, allocations, threshold events, checksums, and figure are recorded in the [static capacity-to-buffer pilot report](experiments/capacity-buffer-pilot/README.md). Its reference normal-shaped generation parameters are exploratory synthetic settings; actual dominant shares and spread after capacity calibration are recorded separately. The pilot contains no arrival or departure simulation and makes no real-server performance claim.

For this demand set, absolute buffers vary nonmonotonically as tasks cross allocation thresholds. Capacity near the upper pivot-task boundary is not necessarily a maximum-buffer configuration. Residual fractions decrease substantially between the paired settings while absolute buffers stay in a similar range. This calibration motivates measuring actual residuals rather than using capacity as a monotone proxy for buffer size.

Section 3.4 reports the first dynamic test of the upper-boundary capacity configuration. Further experiments will compare selected resulting buffer configurations under matched arrival and session traces. Report both interval-level and lifetime utilization, variation in interval durations and average utilization, and full-attempt frequency. Over the same complete intervals, attempt frequency is the reciprocal of mean interval duration; distinguish it from successful-recomputation frequency, which excludes the final failed attempt.

Subsequent experiments should use separate series for dominant-share spread, varying arrival and session parameters within each series, and a compact comparison of representative spread regimes at the end. Higher initial pivot-task regimes remain for pilot assessment. A second, trace-informed stage is deferred; declared task demands remain the allocation inputs and utilization means allocated capacity integrated over time.

### 3.4 Initial low-buffer recomputation pilot

The first dynamic pilot uses the static experiment's $k_0=1.999$ capacities and the same 200 initial users, with initial residual fractions approximately 13.93% and 13.47%. This is a low-initial-buffer test, not an established worst case. Arrivals are Poisson at rate 200 per time unit, and independent exponential sessions have mean one time unit. The initial expected departure intensity is therefore also 200. Incoming declared demands follow the same reference-grid generation law; capacities remain fixed.

Across 32 independent trajectories observed for 100 mean-session durations each, 638,961 arrivals produced 33 successful full recomputations and no observed service-guarantee failures. Approximately 99.9948% of arrivals were served from residual capacity. Attempt frequency was 0.0103125 per observed time unit, or 1.03125 attempts per 100 mean-session time units. Pooled duration-weighted allocated utilization was 75.95% and 69.71% on the two resources.

Every trajectory ends with an unfinished allocation interval. The 33 completed intervals average 6.906 time units, while the 32 unfinished intervals have observed ages averaging 92.879. The completed-only mean is not an estimate of the full interval mean, and it is not reciprocal to attempts divided by total observed time. All lifetimes are right-censored at 100, so the complete mean lifetime remains unestimated.

The [low-buffer recomputation pilot report](experiments/low-buffer-recomputation-pilot/README.md) retains code, raw run and interval outcomes, every full attempt, seeds, exact allocation parameters, checksums, and averaging conventions. The pilot demonstrates buffer-served arrivals for these settings while exposing the utilization and censoring trade-off. It does not establish a general worst case or a causal buffer-size effect.

### 3.5 Experimental departure-triggered utilization policy

An additional policy variant recomputes after a departure when both resources have fallen below 90% of their allocated utilization immediately after the last successful full allocation. The references reset after every successful full allocation, and an empty system is skipped. The original arrival trigger remains active. Both trigger types stop at a failed $k<1$ attempt without applying that allocation.

A wall-limited test used the same demand set, capacities, rates, and random streams as the first original trajectory. Across 115,736.425 mean-session durations and 46,307,328 events, there were 20,879 arrival-triggered and 22,589 departure-triggered full recomputations, with no service-guarantee failure observed. Total frequency was 0.375578 per mean-session duration. Duration-weighted allocated utilization was 85.62% and 78.46%. The lifetime and final interval remain censored.

Over a matched first-100-time-unit prefix with identical arrivals and departures, the original policy used one recomputation and averaged 77.27% / 71.06% utilization. The added-trigger variant used 31 recomputations (16 arrival, 15 departure) and averaged 85.93% / 79.01%. This illustrates increased utilization together with additional recomputations of both types; it does not establish an optimal threshold.

The [utilization-trigger pilot report](experiments/utilization-trigger-pilot/README.md) provides an event-indexed graph using individual post-event values, code, raw interval and attempt outputs, a 10,000-event prefix, and reproduction parameters. The full graph includes every event as a rasterized point; no window averaging is used.

This is an experimental extension. Section 2 currently analyzes the original arrival-triggered mechanism. Departure-triggered reset transitions and associated rewards must be incorporated before applying that analysis to this variant; arrival-only interval identities cannot simply be reused.

## 4. Research status and remaining work

### 4.1 Analytical model

The model is specified from valid initialization to first service-guarantee failure. No admission or post-failure recovery policy is required for this scope.

| Component | Current status |
|---|---|
| Event rules | Defined, including zero-task arrival fallback and retention of the target after departures. |
| Service guarantee | Successful full PDRF requires $k\ge1$; the first attempted recomputation with $k<1$ stops observation. |
| Fairness within an allocation interval | Derived from the common target and final-task rounding. |
| State description | Finite demand-count and target state space before failure. |
| Single-interval quantities | First-event equations for waiting time, accumulated utilization, and terminal task changes. |
| Time to first failure | Almost-sure finite lifetime, finite mean bound, survival distribution, and first two moment equations derived. |
| Lifetime performance | Expected utilization, buffered arrivals, successful and failed attempts, and applied task operations specified by finite linear systems. |
| Allocation-interval aggregation | Expected pre-failure visits and interval aggregation formulas derived. |
| Rolling utilization | Pathwise pre-failure definition and survivor-conditioned expectation derived. |
| Numerical performance | Static and arrival-only pilots, plus a 10% departure-trigger variant, evaluated in preliminary scenarios; broader comparisons and complete-lifetime estimates remain open. |

The analytical specification and finite-system characterization are complete for the stated stochastic model. They do not establish that buffering provides a practically useful advantage; that requires numerical evaluation and validation.

### 4.2 Next step: numerical evaluation and validation

1. Choose valid initial states, capacities, demand parameters, arrival rates, and mean session durations.
2. Evaluate small finite systems and compare their survival, lifetime rewards, interval quantities, and expected recomputation visits. Check event accounting and averaging conventions.
3. Validate with event-driven simulation on matched traces. Report failure times and censoring, completed rolling windows, recomputation costs, and task-operation totals.
4. Explore useful dependence on dominant-share spread, capacity, arrival rate, and session duration. Compare with fresh static PDRF both over common observation horizons and through separate lifetime results.
5. Formalize the departure-triggered policy variant and its reset transitions and rewards if it is retained after evaluation.

The derivations establish analytical targets. Sections 3.3 and 3.4 supply preliminary static and dynamic results; general temporal performance claims require further experiments. Externally observed execution delays are cost measurements; incorporating them into arrival and departure evolution would require an additional timing model.
