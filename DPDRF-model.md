# Dynamic Precomputed Dominant Resource Fairness

## Purpose and scope

DPDRF uses capacity left unallocated by PDRF as a buffer for newcomers. Fitting arrivals receive the allocation implied by the retained target without changing incumbent allocations; departures replenish the buffer. Full allocations are recomputed when the newcomer cannot be served at that target, or after the configured departure-induced utilization drop.

The study evaluates a conditional trade-off among resource utilization, lower-end temporal service, admission response time, scheduler computation, and task interruptions. It compares DPDRF with both non-resetting incremental DRF and an explicitly defined resetting DRF adaptation. The objective is to identify when buffering is useful and when DRF's higher allocation utilization is preferable, rather than establish universal superiority.

Sections 1–2 specify the original plain-PDRF policy and its transient analysis from valid initialization to first service-guarantee failure, without a stationary-distribution postulate. Fairness is bounded within allocation intervals; there is no compensation for historical service across recomputations. Sections 3–4 distinguish that analytical core from the one-pass experimental extension and finite-computation timing model. Their guarantees are not substituted into one another implicitly.

## Document structure

1. Operation and service guarantee.
2. Stochastic analysis up to the first service-guarantee failure.
3. Evaluation design and measurement conventions.
4. Comparative argument, evidence, and remaining work.

## 1. Operation and service guarantee

### 1.1 Resources, users, and sessions

There are $m$ resource types with fixed capacities $R_r>0$, also denoted $B_r$ in the derivations.

User $i$ is active from arrival $a_i$ until departure $b_i$. During this session, the user specifies fixed Leontief constraints through a nonzero, nonnegative integer per-task demand vector $d_i$. The user supplies no explicit maximum task count. PDRF allocates as many tasks as the allocation scheme permits under finite resource capacities, with no separate per-user upper bound on the number of tasks they may be allocated.

We assume that each allocated task continuously utilizes resources according to its user-declared Leontief demand vector. Reported utilization therefore represents modeled consumption under this assumption; discrepancies between declared demands and actual consumption are outside the model, and hardware consumption is not measured from task execution traces.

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

1. **Initialization.** Run a full PDRF allocation for the initial nonempty set. Store $h$, the current task counts, the residual vector, and the allocated resource totals $C_r^{\mathrm{ref}}$ as the post-allocation references. If the system begins empty with no target, initialize at its first arrival.
2. **Arrival.** For newcomer $i$, calculate $\lfloor h/ds_i\rfloor$. If this count is positive and its resource demand fits $L_r$ for every $r$, assign it and keep the incumbent counts and $h$.
3. **Recomputation.** If the newcomer cannot be served by that rule, calculate full PDRF for the enlarged user set. If $k\ge1$, apply the allocation, replace $h$ and the task counts, and reset $C_r^{\mathrm{ref}}$ to the resulting allocated totals. If $k<1$, record the first service-guarantee failure and stop observation without applying that allocation. No rejection, waiting, or capacity-expansion policy after failure is needed for this stopped model.
4. **Departure.** Remove the user and release their entire allocation. If users remain, test whether $C_r<(1-\varepsilon)C_r^{\mathrm{ref}}$ for every resource with positive reference, with current $\varepsilon=0.10$. If so, attempt full PDRF on the survivors, applying a successful allocation and resetting the target and references; stop without applying a failed $k<1$ calculation. Otherwise retain the incumbent counts, target, and references. Skip the trigger when the system empties and retain the target and references for later arrivals.

Apply a full recomputation through $\Delta g_i=g_i^{\mathrm{new}}-g_i^{\mathrm{old}}$, with the newcomer's old count equal to zero at an arrival and only surviving users included after a departure. Release decreases before starting increases. Tasks retained by incumbents can continue undisturbed in the model.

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

### 2.3 State, references, and arrival fit

The state $S$ consists of active demand counts, target $h$, and reference allocation vector $C^{\mathrm{ref}}$. Current task counts and residuals are determined by these data:

```math
g(d;h)=\left\lfloor\frac h{ds(d)}\right\rfloor,\qquad
C_r(S)=\sum_d n_d g(d;h)d_r,\qquad
L_r(S)=B_r-C_r(S).
```

Here $n_d$ is the active count of demand type $d$. At every successful full allocation, set $C_r^{\mathrm{ref}}=C_r$ after applying the new counts. Between full allocations retain both $h$ and $C^{\mathrm{ref}}$, including when the system temporarily empties. A fitting arrival changes neither reference.

The permitted relative decrease is a fixed parameter $\varepsilon\in(0,1]$; the current policy uses $\varepsilon=0.10$. Define $\mathcal R_{\mathrm{ref}}(S)=\{r:C_r^{\mathrm{ref}}>0\}$. After user $i$ departs, first form $S^{-i}$ by removing that user while retaining the old target and references. The departure triggers full PDRF precisely when

```math
n(S^{-i})>0,\qquad
C_r(S^{-i})<(1-\varepsilon)C_r^{\mathrm{ref}}
\quad\text{for every }r\in\mathcal R_{\mathrm{ref}}(S).
```

This uses the post-departure allocation and a strict relative decrease on every referenced resource, not an absolute utilization threshold. For the two-resource pilot, both references are positive and the exact check is $10C_r(S^{-i})<9C_r^{\mathrm{ref}}$ for both resources. Resources with zero reference are ignored, matching the saved implementation. The reference set is nonempty because every successful full allocation serves a nonempty set with nonzero demands. Setting $\varepsilon=1$ disables departure triggers and recovers the original arrival-triggered policy.

A newcomer is served without recomputation when its positive task bundle fits:

```math
A(h,L)=\{d\in\mathcal D:
g(d;h)\ge1,\quad g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```

When placement already guarantees positive service, the count condition is redundant; it introduces no separate probability factor. Let $S^{+d}$ denote the state after a fitting arrival. Every arrival outside $A(h,L)$ triggers full recomputation.

#### Finite state representation

Identical demand types need no user identities under independent exponential sessions: type $d$ departures occur at rate $n_d\delta$, and arrivals at rate $\lambda\pi(d)$. Grouping is an analytical device, not an implementation requirement. Include any initial demand types absent from the arrival support with zero arrival probability.

Every live user holds a positive integer amount of at least one resource, so

```math
n(S)=\sum_d n_d\le N,\qquad
N=\left\lfloor\sum_r B_r\right\rfloor.
```

Finite demand support and bounded counts give finitely many compositions. Each successful full allocation determines $h$ and $C^{\mathrm{ref}}$ from one such composition. Thus the reference-augmented state space is finite. Reference values cannot be reconstructed from the current target alone: different compositions can yield the same target and different rounded totals. This state augmentation is needed for the trigger, although implementation only stores one reference total per resource.

### 2.4 Event classes and recomputation intensity

Write $\mathcal C_A(S)$ and $\mathcal F_A(S)$ for arrival types outside $A(h,L)$ whose full PDRF calculation succeeds or fails:

```math
\mathcal C_A(S)=\{d\notin A(h,L):k(S,d)\ge1\},
\qquad
\mathcal F_A(S)=\{d\notin A(h,L):k(S,d)<1\}.
```

For $d\in\mathcal C_A(S)$, let $\Phi_A(S,d)$ be the successful post-allocation state, with its new target and references. A failed calculation is not applied.

Partition possible departing users into $\mathcal D_0(S)$ (no trigger), $\mathcal D_s(S)$ (trigger and $k\ge1$ on the remaining set), and $\mathcal D_f(S)$ (trigger and $k<1$). An empty remaining set belongs to the no-trigger case. For a successful triggered departure, $\Phi_D(S,i)$ is the full allocation on the survivors, including reset references. Failure at either trigger is retained in the definition because the policy checks $k$ at every full attempt. Existing positive rounded service alone does not certify the full subcycle criterion for a changed demand set.

The total event intensity remains $q(S)=\lambda+n(S)\delta$. The attempt intensities are

```math
a_A(S)=\lambda[1-p(h,L)],\qquad
a_D(S)=\delta\bigl(|\mathcal D_s(S)|+|\mathcal D_f(S)|\bigr).
```

The next-event probabilities are $\lambda p/q$ for a buffered arrival, $a_A/q$ for an arrival attempt, $\delta|\mathcal D_0|/q$ for an ordinary departure, and $a_D/q$ for a departure attempt. Their sum is one.

For any state function $f$, define two unnormalized continuation operators:

```math
(\Omega f)(S)=
\lambda\sum_{d\in A(h,L)}\pi(d)f(S^{+d})
+\delta\sum_{i\in\mathcal D_0(S)}f(S^{-i}),
```

```math
(\Gamma f)(S)=
\lambda\sum_{d\in\mathcal C_A(S)}\pi(d)f(\Phi_A(S,d))
+\delta\sum_{i\in\mathcal D_s(S)}f(\Phi_D(S,i)).
```

$\Omega$ continues within the same allocation interval; $\Gamma$ continues the lifetime after a successful full allocation. Sums over users can equivalently be grouped by demand type with multiplicity $n_d$.

The residual drift from ordinary events is

```math
\delta\sum_{i\in\mathcal D_0(S)}g_i d_{ir}
-\lambda\sum_{d\in A(h,L)}\pi(d)g(d;h)d_r.
```

For a successful departure attempt the whole event changes residuals by $L_r(\Phi_D(S,i))-L_r(S)$, including the initial release. For a successful arrival attempt use $L_r(\Phi_A(S,d))-L_r(S)$. Add these changes times their event rates to obtain the live-event drift. Failed attempts are stopping events; no failed candidate allocation is applied.

### 2.5 Time, utilization, and arrivals within an allocation interval

Let $\theta$ be time to the next full recomputation attempt, triggered by either event type. Define

```math
T(S)=\mathbb E_S[\theta],\qquad
Q_r(S)=\mathbb E_S\!\left[\int_0^\theta u_r(X(s))\,ds\right],
\qquad
u_r(S)=C_r(S)/B_r.
```

Both have units of time. Integrate the pre-event allocation up to the terminal event; the allocation following that attempt belongs to the next interval if it succeeds.

Condition on the exponentially distributed next-event time, whose mean is $1/q(S)$, and its event class. Ordinary events continue; either attempt ends the interval. Hence

```math
\boxed{q(S)T(S)=1+(\Omega T)(S),\qquad
q(S)Q_r(S)=u_r(S)+(\Omega Q_r)(S).}
```

The reference vector is part of each destination state in these equations.

#### Finiteness and bounds

From any live state, $N+1$ consecutive arrivals without departures must trigger an attempt. Before that attempt, each next event is an arrival with conditional probability at least $a=\lambda/(\lambda+N\delta)$. Put $\beta=a^{N+1}>0$. Each block of at most $N+1$ events therefore has conditional probability at least $\beta$ of reaching an attempt. Every holding time has mean at most $1/\lambda$, giving

```math
\frac1{q(S)}\le T(S)\le\frac{N+1}{\lambda\beta}<\infty,
\qquad 0\le Q_r(S)\le T(S).
```

An earlier departure attempt can only shorten this time. The former lower bound $1/\lambda$ does not apply: an interval may now end before any arrival. The block bound establishes finiteness, not a useful numerical estimate. The finite interval equations have unique solutions. With $M=\mathrm{diag}(q)-\Omega$ as a matrix on live states, $T=M^{-1}\mathbf1$ and $Q_r=M^{-1}u_r$.

#### Arrival accounting at the terminal event

Let $e_A(S)$ be the probability that the next attempt is arrival-triggered. Conditioning on the next event gives

```math
q(S)e_A(S)=a_A(S)+(\Omega e_A)(S).
```

Every arrival before the terminal event is buffer-served; the terminal event contributes one further arrival precisely when it is arrival-triggered. Stopping the compensated Poisson arrival count is valid because $\mathbb E\theta<\infty$. Thus

```math
\boxed{A_{\mathrm{buf}}(S)=\lambda T(S)-e_A(S).}
```

Equivalently $qA_{\mathrm{buf}}=\lambda p+\Omega A_{\mathrm{buf}}$. The original formula $\lambda T-1$ is recovered only when departure triggers are disabled. Departures that replenish the buffer are already represented in the state evolution.

### 2.6 Applied task changes at full attempts

For a successful arrival attempt, count the newcomer with old allocation zero:

```math
C_{A,+}(S,d)=g_{\mathrm{new}}'
+\sum_{i\ \mathrm{incumbent}}[g_i'-g_i]_+,\qquad
C_{A,-}(S,d)=\sum_{i\ \mathrm{incumbent}}[g_i-g_i']_+,
```

where $[x]_+=\max(x,0)$. For a successful departure attempt, compare allocations only on survivors:

```math
C_{D,+}(S,i)=\sum_{j\ne i}[g_j'-g_j]_+,\qquad
C_{D,-}(S,i)=\sum_{j\ne i}[g_j-g_j']_+.
```

The departing user's release is an ordinary departure operation and is excluded from recomputation costs. Initial assignments and fitting-arrival starts are also excluded. Release decreases before starting increases; retained tasks can continue undisturbed in the model.

Define the successful-recomputation operation rates

```math
r_\pm(S)=
\lambda\sum_{d\in\mathcal C_A(S)}\pi(d)C_{A,\pm}(S,d)
+\delta\sum_{i\in\mathcal D_s(S)}C_{D,\pm}(S,i).
```

Let $V_\pm(S)$ be expected applied starts/stops at the next attempt, zero if it fails. Then

```math
q(S)V_\pm(S)=(\Omega V_\pm)(S)+r_\pm(S).
```

A failed candidate allocation incurs no applied recomputation operations, but its computation is counted. At a departure failure, the user's departure has already occurred; no further changes or shutdown operations after stopping are included.

### 2.7 First service-guarantee failure and finite lifetime

Start from a valid post-initialization state $S_0$. Let $\dagger$ be absorbing failure, and let $\zeta$ be the first event time at which a triggered full PDRF calculation has $k<1$. This includes both trigger types. Observe allocations on $[0,\zeta)$.

A buffer-served arrival is not followed by a hypothetical static-PDRF test: it already receives positive feasible service. A trigger itself is not failure. A failed full PDRF calculation need not imply physical infeasibility of one task per user under another allocation. If initialization fails, lifetime is zero; otherwise initialization costs are separate.

#### Almost-sure absorption

Whatever successful recomputations occur, $N+1$ consecutive arrivals with no departures must force failure: more than $N$ positive-service users cannot fit. The conditional event-block probability is at least $\beta$ from Section 2.5, uniformly over the reference-augmented live states. Therefore

```math
\Pr_S(\zeta<\infty)=1,\qquad
\frac1{q(S)}\le\mathcal T(S):=\mathbb E_S[\zeta]
\le\frac{N+1}{\lambda\beta}<\infty.
```

This does not require independent blocks. The same block argument bounds event-count tails geometrically and establishes finite second moments. The lower bound again uses the first event time, since a departure may trigger failure.

#### Generator, moments, and survival

For a live-state function $f$, the killed generator is

```math
Gf=\Omega f+\Gamma f-qf.
```

All arrival and departure destinations, including reset references, are included through the two operators. Define failure intensities

```math
b_A(S)=\lambda\sum_{d\in\mathcal F_A(S)}\pi(d),\qquad
b_D(S)=\delta|\mathcal D_f(S)|,\qquad b=b_A+b_D.
```

Transitions to failure have zero continuation, and $G\mathbf1=-b$. Conditioning on the first event gives

```math
q(S)\mathcal T(S)=1+(\Omega\mathcal T)(S)+(\Gamma\mathcal T)(S),
```

and, for $\mathcal T_2(S)=\mathbb E_S[\zeta^2]$,

```math
q(S)\mathcal T_2(S)=
2\mathcal T(S)+(\Omega\mathcal T_2)(S)+(\Gamma\mathcal T_2)(S).
```

Because absorption occurs from every reachable live state, $-G$ is invertible:

```math
\mathcal T=(-G)^{-1}\mathbf1,\qquad
\mathcal T_2=2(-G)^{-2}\mathbf1,\qquad
\mathrm{Var}_S(\zeta)=\mathcal T_2(S)-\mathcal T(S)^2.
```

Let $e_S$ select the initial state and $\mathbf1$ be the ones vector. Survival and failure density are

```math
s_S(t)=\Pr_S(\zeta>t)=e_S e^{Gt}\mathbf1,\qquad
f_S(t)=e_S e^{Gt}b.
```

The probabilities of eventual failure at an arrival or departure are respectively

```math
F_A=(-G)^{-1}b_A,\qquad F_D=(-G)^{-1}b_D,\qquad
F_A+F_D=\mathbf1.
```

The state system can be too large to enumerate in practice; finiteness supplies an exact characterization, not an implementation requirement.

### 2.8 Lifetime utilization, counts, and operations

Let $\mathcal Q_r(S)$ be expected accumulated utilization up to $\zeta$. The lifetime first-event equation replaces the constant $1$ by $u_r(S)$, so

```math
(-G)\mathcal Q_r=u_r,\qquad
0\le\mathcal Q_r(S)\le\mathcal T(S).
```

For finite horizon $t$,

```math
D_S(t)=\mathbb E_S[\min(\zeta,t)]
=\int_0^t e_S e^{Gs}\mathbf1\,ds,\qquad
Y_{r,S}(t)=\mathbb E_S\!\left[\int_0^{\min(\zeta,t)}
u_r(X(s))\,ds\right]
=\int_0^t e_S e^{Gs}u_r\,ds.
```

$Y_{r,S}(t)/D_S(t)$ is pooled duration-weighted utilization across independent runs; $\mathcal Q_r(S)/\mathcal T(S)$ is its complete-lifetime counterpart. Neither is the expected individual-run ratio. Include only actual pre-failure operating duration, without post-failure idle time.

#### Trigger-specific recomputation counts

Define successful attempt rates

```math
r_{A,s}(S)=\lambda\sum_{d\in\mathcal C_A(S)}\pi(d),\qquad
r_{D,s}(S)=\delta|\mathcal D_s(S)|.
```

Expected successful counts and buffered-arrival counts solve

```math
(-G)\mathcal N_A=r_{A,s},\qquad
(-G)\mathcal N_D=r_{D,s},\qquad
\mathcal N=\mathcal N_A+\mathcal N_D,\qquad
(-G)\mathcal A_{\mathrm{buf}}=\lambda p.
```

There is exactly one final failed attempt. Expected full attempts are $\mathcal N+1$, split as $\mathcal N_A+F_A$ and $\mathcal N_D+F_D$ by trigger. The corrected lifetime arrival identity is

```math
\boxed{\mathcal A_{\mathrm{buf}}(S)+\mathcal N_A(S)+F_A(S)
=\lambda\mathcal T(S).}
```

Only arrival-triggered attempts count as arrivals. It would be incorrect to substitute total $\mathcal N$ or to assume the final attempt is an arrival.

As a second accounting check, let $\mathcal D_{\mathrm{ord}}=(-G)^{-1}(\delta|\mathcal D_0|)$ be expected nontriggering departures and let $\mathcal H=(-G)^{-1}n$ be expected integrated live population. Then

```math
\mathcal D_{\mathrm{ord}}+\mathcal N_D+F_D=\delta\mathcal H.
```

These stopping identities follow from the compensators of the arrival and departure counts; bounded population and finite expected lifetime ensure integrability.

#### Applied operations and computation costs

Expected applied starts/stops over the lifetime satisfy

```math
(-G)\mathcal V_\pm=r_\pm.
```

The pooled mean operations per successful full recomputation is $(\mathcal V_++\mathcal V_-)/\mathcal N$ when $\mathcal N>0$. Pooled successful and attempted recomputation rates are $\mathcal N/\mathcal T$ and $(\mathcal N+1)/\mathcal T$. These are lifetime ratios, not averages of individual-run ratios. A run with no successful full recomputation has no per-success mean.

If $c_A(S,d)$ and $c_D(S,i)$ are costs of full attempts, including failed ones, define

```math
r_{\mathrm{comp}}(S)=
\lambda\sum_{d\notin A(h,L)}\pi(d)c_A(S,d)
+\delta\sum_{i\in\mathcal D_s(S)\cup\mathcal D_f(S)}c_D(S,i).
```

Then expected total computation cost is $(-G)^{-1}r_{\mathrm{comp}}$. These costs do not advance the stochastic clock without an additional execution-delay model.

### 2.9 Combining intervals through expected visits

Let $\mathcal E$ be reachable post-initialization and successful post-recomputation states, including their references. For destination $S'\in\mathcal E$, let $J_{S'}(x)$ be the probability that the next full attempt succeeds and produces $S'$, starting from intermediate state $x$. First-event conditioning gives

```math
q(x)J_{S'}(x)=(\Omega J_{S'})(x)
+\lambda\sum_{d\in\mathcal C_A(x)}
\pi(d)\mathbf1_{\{\Phi_A(x,d)=S'\}}
+\delta\sum_{i\in\mathcal D_s(x)}
\mathbf1_{\{\Phi_D(x,i)=S'\}}.
```

Define $P(S,S')=J_{S'}(S)$. Its row sum is one minus the probability that the next attempt fails. From an initial row distribution $\eta$ on $\mathcal E$, expected numbers of interval starts are

```math
\omega=\eta+\omega P=\eta(I-P)^{-1}.
```

Almost-sure failure with finite expected event count makes the inverse well defined. $\omega$ gives the expected number of visits to each post-allocation state before failure. The original aggregation identities remain valid with the revised interval quantities:

```math
\mathbb E_\eta[\zeta]=\sum_S\omega(S)T(S),\qquad
\mathbb E_\eta\!\left[\int_0^\zeta u_r(X(s))\,ds\right]
=\sum_S\omega(S)Q_r(S),
```

```math
\mathbb E_\eta[\text{applied recomputation operations}]
=\sum_S\omega(S)[V_+(S)+V_-(S)],
```

```math
\mathbb E_\eta[\text{full attempts}]=\sum_S\omega(S),\qquad
\mathbb E_\eta[\text{successful full recomputations}]
=\sum_S\omega(S)-1.
```

Both trigger types now end intervals. The last interval ends in failure.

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


## 3. Evaluation design and measurement conventions

### 3.1 Three policies and matched observation

Use identical declared demand vectors, initial users, capacities, arrivals, and exogenous session departures for the compared policies. Sessions continue to age while users wait; completion times are not inferred from delivered work. The present results concern resource-holding sessions, not a model in which allocating more tasks shortens a job's lifetime.

| Policy | Arrivals and resource releases | Incumbent reallocation |
|---|---|---|
| Non-resetting DRF | Continually fill in ascending current allocated dominant share, skipping non-fitting users; newcomers enter at zero. | Initial fill only; incumbent task counts decrease only on external departure. No reserved buffer. |
| Resetting DRF | Use the same iterative filling mechanism. A newcomer whose first task does not fit outside filling triggers a reset; arrivals during filling join without restarting it. | Release all allocations and fill from zero. The relative departure-drop trigger also applies outside filling. No reserved buffer or historical-service compensation. |
| DPDRF | Admit from residual capacity at the retained target, using the current extension/cutoff rule when enabled. | Recompute on arrival insufficiency or the relative departure-drop trigger; apply task-count differences. |

These are specified dynamic adaptations. Results for the release-all comparator must not be attributed to every possible interruptive DRF implementation. In particular, computing a DRF allocation in the background and applying only net changes would be a different comparator. Fresh PDRF at every event remains a diagnostic for the original buffering mechanism, not the main performance benchmark.

The analytical core and early pilots use instantaneous computation. In the finite-computation prototype, DRF applies assignments as their calculations finish and incorporates events between steps. DPDRF retains incumbent allocations while calculating a processed-pool snapshot, discards departed users' candidate assignments, releases decreases before applying increases, and processes pending arrivals FIFO. External departures release resources immediately. Initialization computation is included in the timing pilots. A session can end before receiving service; the analytical model's instantaneous positive-service premise must not be asserted unchanged for this extension.

Observe each DPDRF variant to its defined first guarantee failure or prescribed horizon, and report lifetimes separately. Use a common endpoint when comparing policies on a shared trace: the earliest applicable failure or experiment end. DRF permits waiting and has no equivalent full-subcycle failure criterion. A failed PDRF calculation does not establish physical infeasibility under every allocation rule. Record initial cohorts, incomplete sessions, failed initialization, and unfinished filling/recomputation periods explicitly.

### 3.2 Workload controls and current settings

The main series has two resource types. Generate integer demands, calibrate the capacity ratio by bisection against aggregate normalized demands, and freeze capacities throughout each trajectory. Preserve the distinction between absolute demands and normalized dominant shares. Record the actual dominant-share mean, standard deviation, coefficient of variation, and task counts after calibration.

The agreed baseline is initial $k_0=1.5$, with a 7.5% extension reserve parameter and a 10% relative departure-drop trigger. Keep $k$ unrounded before multiplying the user ratios and floor only the final task proposals. The extension makes one ascending base-allocated-dominant-share pass, grants at most one extra task per user when it fits the protected reserve, and saves the last granted extra's pre-extra share as the newcomer cutoff. Nearest-integer arrivals and unreserved extension are historical variants.

The reserve parameter limits extension extras; it does not reduce base PDRF allocations to force a given residual fraction. Measure actual post-full and rolling residuals. In the capacity-scaled pilot, 4× capacity permits buffers below 7.5% under the unchanged rule.

Use separate controlled series for:

- Dominant-share spread, holding arrival and session parameters fixed.
- Capacity/task scale with demands and traces fixed; the completed pilot uses multipliers 1, 2, and 4, giving initial $k_0=1.5,3,6$.
- Event intensity and mean session duration, separating a common rescaling of time from changes in expected population.
- Explicit duration heterogeneity at fixed mean, if included in the final matrix; this remains unrun and is not assumed to benefit DPDRF.

Poisson arrivals and exponential sessions define the analytical case. Alternative duration distributions are numerical sensitivity cases, not automatic applications of Section 2. When isolating duration heterogeneity, first keep demands independent of duration. The exponential law already varies individual durations; a short/long mixture is an additional controlled experiment.

The timing pilots use two matched 10-unit prefixes, 200 initial users, arrival rate 200/unit, and exponential mean residence one unit. A one-second mapping means 200 arrivals/s and one-second mean residence; a one-minute mapping means 3.33 arrivals/s and one-minute mean residence. These are explicit physical-time mappings, not claims of a production workload fit. Older four-trace results use 100-unit horizons and initial $k_0=1.999$; retain their historical settings.

### 3.3 Measures and averaging

- **Utilization and buffers.** Integrate each resource's allocation fraction over the full observed time, including filling, computation, and unfinished final intervals. Report percentages, interval-to-interval variation, actual residual vectors, and arrivals served without full recomputation. Hold post-full utilization over its subsequent interval only as a duration-matched accounting reference, not a counterfactual.
- **Temporal service.** Record $J_i=\int_{a_i}^{b_i}g_i(t)ds_i\,dt$ and session-average share $\bar q_i=J_i/(b_i-a_i)$, including waiting as zero service. The primary accumulated-service distribution weights each completed user equally. Report its minimum, lower percentiles, median, and distribution curves. Session-average and duration-weighted measures are separate, clearly labeled statistics. Identify initial users and report incomplete sessions separately.
- **Waiting and non-service.** Report ordinary absolute mean and tail waiting to first service among served users, including zero waits, plus positive-wait summaries and counts departing unserved. Do not duration-weight waiting or silently exclude unserved users from service distributions.
- **Computation.** Record total controller work/time, modeled busy fraction when computation advances the clock, heap/fit steps, full attempts, successful recomputations, and unfinished work. Separate initialization and trigger types. A single calculation's cost and its frequency are distinct. Non-resetting DRF has no directly equivalent count of completed full reallocations after initialization.
- **Task operations.** Count starts and stops separately, distinguishing initialization, external departures, direct admissions, and scheduler-induced changes. DPDRF applies net differences; release-all DRF stops existing tasks even if the final allocation later restores the same count. Counting only final net differences would understate that comparator's executed operations. Preserve counts per successful recomputation and totals over matched horizons.
- **Guarantee lifetime.** Report failure times, survival at observation horizons, and censoring. Where failures remain unobserved, do not claim a complete mean lifetime. Completed-only interval durations and attempt counts divided by total observed time are different summaries when final intervals are unfinished.

Pool utilization by dividing total integrated utilization by total observed duration. Pool per-success task changes by dividing operations by successful subsequent recomputations; neither ratio is generally the arithmetic mean of per-run ratios. Report variation across independent traces and distinguish repeated policy evaluations on one trace from independent workloads.

Tasks continuously consume the declared Leontief vectors in this model. Utilization is modeled consumption under that premise; no discrepancy from hardware task-execution traces is measured.

### 3.4 Timing and comparison boundaries

Finite scheduler computation must affect event ordering if utilization during filling is measured. Postprocessing operation counts alone cannot reconstruct arbitrary counterfactual schedules. Save workload traces and replay them under explicit timing assumptions; include zero-computation controls at each capacity.

Current costs are calibrated Python prototype measurements, with observer and logging work excluded, then inserted into a serial-controller timing model. They are not production scheduler speed measurements or asymptotic lower bounds. The implementation includes failed-fit checks and reconsideration of blocked users; heap selection alone does not determine complete event cost. Initial fixed-pool timings also depend on the total number of tasks assigned, not just user count.

Task execution changes are treated as instantaneous and may be carried out independently of scheduling. Report switching counts without converting them to wall-clock delay. A deployment may later supply hardware-specific costs, but CPU time and switching/memory costs must not be added without a common unit and justified weights.

Section 2's arrival-accounting and renewal identities apply to its stated plain, instantaneous policy. The one-pass extension and delayed snapshots require their own stated checks; the existing analysis is not a temporal max-min theorem for them. Scientific comparisons use matched assumptions. Industry observations with different utilization definitions belong to commercial context, not the paper's matched benchmark.

## 4. Comparative argument, evidence, and remaining work

### 4.1 Final study frame

DPDRF exploits residual capacity as an admission buffer between full allocations. Its contribution is a mechanism and analysis, together with a characterization of when buffering offers a useful balance among utilization, lower-end service, computation, and interruptions. It need not dominate either DRF adaptation on every objective.

The comparison has two complementary parts. Non-resetting DRF tests whether redistribution is worth its service benefit when incumbent work could continue. Resetting DRF tests the cost of repeatedly readjusting incumbent allocations under the specified release-all policy. Retain both: a cost incurred by resetting is not evidence that iterative DRF itself cannot keep up.

| Operating condition or requirement | Relevant DPDRF property | Evidence and scope |
|---|---|---|
| Assignment work is material relative to event intervals | Buffered admissions avoid repeated full allocation work and release/refill periods. | In the fast, capacity-scaled prototype, DPDRF exceeds resetting DRF's utilization at tested 2×/4× capacities. This is policy- and implementation-specific. |
| Prompt newcomer admission matters | Most arrivals require only retained-target arithmetic and a fit check; full computations are infrequent. | The first sweep favors DPDRF on newcomer mean, p95 and p99 response in the tested cells. Initial-pool startup has a different tail distribution; no universal one-computation worst-case bound is claimed. |
| Protecting the lower end of accumulated service matters | Incumbents can be readjusted while arrivals receive retained-target allocations between updates. | DPDRF improves measured lower service percentiles over non-resetting DRF. This is distributional evidence, not universal temporal max-min dominance. |
| Task interruptions are costly | Apply net changes and retain unaffected incumbent tasks. | Far fewer switches than release-all resetting DRF were counted. Hardware-specific execution savings are not measured; non-resetting DRF has no scheduler-induced stops. |
| Scheduler computation is cheap relative to the workload timescale | The computational utilization advantage weakens. | Resetting DRF can provide higher utilization and stronger lower-end service. DPDRF still computes and changes tasks less often under the tested rules. |
| High occupancy and uninterrupted incumbent execution take priority | Buffering and redistribution may be unnecessary costs. | Non-resetting DRF retains high utilization with modest mean waiting and no scheduler-induced stops, but weaker lower-end service. |

“Between the alternatives” describes an allocation strategy, not a theorem that every metric lies numerically between them. At fast timescales DPDRF can improve both utilization and low-end service over resetting DRF; at slower timescales resetting DRF can outperform it on those objectives. The governing quantities include event intensity, active population, task counts, and computation times, not session duration alone.

### 4.2 Numerical checkpoint: first sweep batch

The [first sweep batch](experiments/incremental-drf-pilot/sweep-batch-01/README.md) is complete: three reference demand spreads (0.05, 0.15, 0.25), three capacity multipliers (1×, 2×, 4×), two independent replicate blocks, and three timing conditions (zero, one-second and one-minute mappings). Each case evaluates all three policies: 18 workload/capacity cases and 162 policy trials. Every replicate regenerates its initial pool and newcomer demands. Capacity and policy conditions share traces; spread conditions are paired through their random seeds. There are two independent replicate blocks, not 18 independent statistical replicates.

At one-second mean residence, mean utilization differences between DPDRF and resetting DRF are:

| Reference spread | 1× capacity: R1 / R2 | 2× capacity: R1 / R2 | 4× capacity: R1 / R2 |
|---|---:|---:|---:|
| 0.05 | -4.01 / -4.23 pp | -0.85 / -1.16 pp | +3.15 / +3.14 pp |
| 0.15 | -3.21 / -2.91 pp | +1.76 / +1.87 pp | +8.89 / +9.23 pp |
| 0.25 | +0.65 / +0.75 pp | +7.57 / +7.73 pp | +16.50 / +16.71 pp |

Positive differences favor DPDRF. At 4× every spread/resource cell favors DPDRF in both replicates. At 2× the direction depends on spread. The small positive averages at spread 0.25/1× come from opposite replicate directions and do not establish a reliable crossover. Absolute resource utilization also varies with the sampled pool and its calibrated capacity ratio; paired differences and replicate ranges accompany the means.

![Utilization differences by spread, capacity, and timescale](experiments/incremental-drf-pilot/sweep-batch-01/utilization_regions.png)

At the one-minute mapping, resetting DRF has higher mean utilization in all 18 resource cells. Non-resetting DRF maintains high utilization across the batch; its fast-scale mean resource utilizations range approximately 96.7–99.7%. The fast-scale modeled controller occupancy ranges are 0.17–0.33% for DPDRF, 15.2–54.5% for resetting DRF, and 4.38–5.16% for non-resetting DRF. These are calibrated prototype outputs, not production speed measurements or a demonstrated event-processing instability.

Newcomer mean, p95 and p99 first-service response favor DPDRF over both comparators in all nine spread/capacity cells at both nonzero timing mappings. All-user response tails are different: the simultaneous initial pool includes startup costs, and DPDRF does not uniformly improve those percentiles over resetting DRF. The report keeps both cohorts and unserved counts; it does not silently discard startup to obtain a response advantage.

DPDRF's pooled fifth-percentile accumulated service is approximately 1.7–3.1 times non-resetting DRF's across the tested finite-time settings. This is lower-end distributional evidence, not a temporal max-min theorem. Raw records identify initial users, incomplete sessions and users departing unserved. Service distributions give each completed user equal weight.

The batch records actual rolling residuals, duration-matched post-full references, response tails, controller work, switching, and completed allocation-interval variation. The nominal 7.5% reserve still limits extension extras only. All 36 zero-time oracle checks passed; no guarantee failure occurred in this batch, so its lifetimes remain censored at the 10-unit horizon.

The earlier [three-policy pilot](experiments/incremental-drf-pilot/timing-nonreset-results/README.md) and [capacity-scaled pilot](experiments/incremental-drf-pilot/timing-capacity-results/README.md) retain their fixed-initial-pool observations. The [capacity-selection pilot](experiments/incremental-drf-pilot/capacity-sensitivity-results/README.md) observed early guarantee failures at initial $k_0=1.001$, while 1.5 and 1.999 reached their horizons. That threshold is PDRF's service-guarantee requirement, not a physical infeasibility theorem. The [reserve regressions](experiments/incremental-drf-pilot/reserve-refinement-results/README.md) remain the basis for treating reserve as use-case dependent; further reserve optimization is paused.

The [per-user scatterplot gallery](experiments/incremental-drf-pilot/sweep-batch-01/service-scatterplots/README.md) now covers all three policies, spreads and capacities at both physical timescales, using saved records only. Rows show demand spread and columns show algorithms. Separate figures show session-average dominant share and accumulated dominant-share service against per-task $ds_i$, with common axes, equal user weights, both replicate blocks pooled, and zero-service users retained. Completed cohorts match across policies; sessions censored at the horizon are excluded from these completed-session plots.

These plots are central to presentation: they expose the wide service dispersion under non-resetting DRF and the tighter distributions under the two reallocating policies. Comparable concentration is empirical evidence, not proof of equal fairness. Accumulated service also reflects session duration; the session-average view removes that direct factor. The fast-scale capacity/spread interaction is descriptive; attributing it to assignment work versus reset frequency requires checking those components.

Keep the main comparison reviewable: one compact table of utilization, lower-end service, absolute mean first-service waiting, computation and task starts/stops, with repeated parameter labels grouped. Embed representative scatterplots rather than merely linking image files. Tail waiting statistics, cohort details and run-to-run variation belong in supporting tables. Formal latency hypothesis testing is deferred; percentile win counts alone are not an inferential conclusion.

### 4.3 Boundaries of the argument

The core model and preliminary numerical evidence constitute the frame; the full operating region and uncertainty remain to be resolved. No exact crossover, universal optimal reserve, production speedup, deployment market value, or universal temporal-fairness theorem has been established.

Resetting DRF is one explicit adaptation and intentionally releases all resources at a trigger. Its comparison with DPDRF includes that design choice. The non-resetting comparator controls against mistaking the cost of that choice for an inherent iterative-allocation defect. A different DRF reallocation design could have a different trade-off.

Potential applications can be identified by their requirements: repeated fair readjustment, protection of lower-end service, and sensitivity to interruptions or controller work. An exact application match is not a prerequisite for completing this study. Finding an application or showing commercial value is separate from the scientific comparison. The [industry-context review](docs/utilization-context.md) remains background with different measurement assumptions.

Multi-agent AI is a potential application for the Discussion only. Where a joint output depends on several agents and resource shortages impair their processing, protecting lower-end allocation may matter to system reliability. The present results motivate that possibility; they do not establish a mapping from resources to agent reliability or demonstrate improved output quality. Testing that relationship is a separate study and is not required to complete this paper.

### 4.4 Remaining work and manuscript route

1. **Evaluate heterogeneous session durations.** This remains the next substantive workload question. Specify and approve a matched design before running it; test whether longer-lived incumbents change service dispersion, lower-end service and the trade-off between policies. Do not presume DPDRF superiority. No distribution family, parameter grid, run budget or new experiment start was agreed at this checkpoint.
2. **Strengthen the numerical evidence.** Add independent repetitions and longer horizons where needed, and target temporal-load/timescale resolution using the first batch's variation. Preserve separate spread series and controlled capacity/task-scale comparisons, both DRF adaptations, shared workloads, zero-cost controls, actual residuals and separate start/stop counts. Keep the nominal 7.5% reserve; further buffer optimization remains paused.
3. **Check computation and formal claims.** Tighten calibration and common timing boundaries; distinguish prototype timings from operation counts. Preserve Sections 1–2 for the plain instantaneous policy. Verify the extension and finite-computation semantics and prove any additional properties claimed in the manuscript. Capacity increases also raise non-resetting DRF's initial filling work; its relatively stable aggregate controller occupancy is not capacity invariance. Initialization is included and should remain distinguishable from subsequent operation.
4. **Draft the manuscript section by section.** Begin with the model and algorithm, followed by the transient analysis, experimental design, results, and discussion/limitations. Write the introduction, related work and abstract after the core body is settled. Review conceptual framing before detailed mathematics. Lead the results with representative service scatterplots and compact trade-off tables. A first draft before the weekend and possible arXiv submission before the Berkeley application deadline are aspirations, not completed milestones; reserve time for author review and submission processing. Application-specific AI reliability validation remains outside this study.

Checkpoint: 27 November 2026. The scatterplots and their reproduction script are committed; no new simulations or hypothesis tests were launched during today's presentation/statistical discussion. Manuscript drafting has not yet begun.

The conceptual comparison is now fixed; subsequent work should increase numerical resolution and validate the claims within this frame. The precise sweep matrix, run budget, repetitions and start still require explicit confirmation before new experiments. This documentation update launches no new workload runs.

This is the sole current roadmap. The [experiment index](experiments/README.md) lists completed work; individual reports and the [25 November checkpoint](docs/checkpoint-2026-11-25.md) retain historical definitions and observations.
