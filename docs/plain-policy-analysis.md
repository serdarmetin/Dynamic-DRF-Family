# Plain DPDRF: arrival–departure analysis

**Status: reviewed and accepted by the author, 28 November 2026.** This is the detailed analytical companion to the [current model](../DPDRF-model.md). It retains the established derivations for plain DPDRF, including the departure trigger, interval rewards, and first service-guarantee failure.

Notation follows the reviewed chapter: R_r denotes total capacity, nu(S) the total event rate, and rho the lower bound on an event being an arrival. The generic finite demand law is specified here; the experimental generator is defined in the model's evaluation preliminaries.

In matrix equations, state functions are column vectors indexed by reachable pre-failure states; $\mathbf1$ denotes the column vector of ones, and $\mathrm{diag}(\nu)$ the diagonal matrix of event rates.

Time zero is a valid post-initialisation state. Computation and allocation changes are instantaneous in this analysis. Initialisation costs and the finite-computation experiments are separate. The state includes retained references throughout.

## 1 Arrival and departure model

Arrivals form a Poisson process with rate $\lambda>0$. Sessions have independent exponential durations with departure rate $\delta>0$ and mean $\tau=1/\delta$. Demand vectors are independent draws, independent of arrivals and session durations, and remain fixed during a session. Departures release the entire allocation. Allocation changes are instantaneous in this stochastic model; computation and execution costs are evaluated separately.

Demand vectors are drawn from a finite set $\mathcal D$ with probabilities $\pi(d)\ge0$ summing to one. Vectors are nonzero and have nonnegative integer components. Include initially present types with zero arrival probability when needed. This general demand law is independent of the particular experimental generator.

## 2 State, references, and arrival fit

The state $S$ consists of active demand counts, target $h$, and reference allocation vector $C^{\mathrm{ref}}$. Current task counts and residuals are determined by these data:

```math
g(d;h)=\left\lfloor\frac h{ds(d)}\right\rfloor,\qquad
C_r(S)=\sum_d n_d g(d;h)d_r,\qquad
L_r(S)=R_r-C_r(S).
```

Here $n_d$ is the active count of demand type $d$. At every successful full allocation, set $C_r^{\mathrm{ref}}=C_r$ after applying the new counts. Between full allocations retain both $h$ and $C^{\mathrm{ref}}$, including when the system temporarily empties. A fitting arrival changes neither reference.

The permitted relative decrease is a fixed parameter $\varepsilon\in(0,1]$; the current policy uses $\varepsilon=0.10$. Define $\mathcal R_{\mathrm{ref}}(S)=\{r:C_r^{\mathrm{ref}}>0\}$. After user $i$ departs, first form $S^{-i}$ by removing that user while retaining the old target and references. The departure triggers full PDRF precisely when

```math
n(S^{-i})>0,\qquad
C_r(S^{-i})<(1-\varepsilon)C_r^{\mathrm{ref}}
\quad\text{for every }r\in\mathcal R_{\mathrm{ref}}(S).
```

This uses the post-departure allocation and a strict relative decrease on every referenced resource, not an absolute utilisation threshold. For the two-resource pilot, both references are positive and the exact check is $10C_r(S^{-i})<9C_r^{\mathrm{ref}}$ for both resources. Resources with zero reference are ignored, matching the saved implementation. The reference set is nonempty because every successful full allocation serves a nonempty set with nonzero demands. Setting $\varepsilon=1$ disables departure triggers.

A newcomer is served without recomputation when its positive task bundle fits:

```math
A(h,L)=\{d\in\mathcal D:
g(d;h)\ge1,\quad g(d;h)d_r\le L_r\ \forall r\},
\qquad
p(h,L)=\sum_{d\in A(h,L)}\pi(d).
```

Let $S^{+d}$ denote the state after a fitting arrival. Every arrival outside $A(h,L)$ triggers full recomputation.

#### Finite state representation

Identical demand types need no user identities under independent exponential sessions: type $d$ departures occur at rate $n_d\delta$, and arrivals at rate $\lambda\pi(d)$. Grouping is an analytical device, not an implementation requirement. Include any initial demand types absent from the arrival support with zero arrival probability.

Every live user holds a positive integer amount of at least one resource, so

```math
n(S)=\sum_d n_d\le N,\qquad
N=\left\lfloor\sum_r R_r\right\rfloor.
```

Finite demand support and bounded counts give finitely many compositions. Each successful full allocation determines $h$ and $C^{\mathrm{ref}}$ from one such composition. Thus the reference-augmented state space is finite. Reference values cannot be reconstructed from the current target alone: different compositions can yield the same target and different rounded totals. This state augmentation is needed for the trigger, although implementation only stores one reference total per resource.

## 3 Event classes and recomputation intensity

Write $\mathcal C_A(S)$ and $\mathcal F_A(S)$ for arrival types outside $A(h,L)$ whose full PDRF calculation succeeds or fails:

```math
\mathcal C_A(S)=\{d\notin A(h,L):k(S,d)\ge1\},
\qquad
\mathcal F_A(S)=\{d\notin A(h,L):k(S,d)<1\}.
```

For $d\in\mathcal C_A(S)$, let $\Phi_A(S,d)$ be the successful post-allocation state, with its new target and references. A failed calculation is not applied.

Partition possible departing users into $\mathcal D_0(S)$ (no trigger), $\mathcal D_s(S)$ (trigger and $k\ge1$ on the remaining set), and $\mathcal D_f(S)$ (trigger and $k<1$). An empty remaining set belongs to the no-trigger case. For a successful triggered departure, $\Phi_D(S,i)$ is the full allocation on the survivors, including reset references. Failure at either trigger is retained in the definition because the policy checks $k$ at every full attempt. Existing positive rounded service alone does not certify the full subcycle criterion for a changed demand set.

The total event intensity remains $\nu(S)=\lambda+n(S)\delta$. The attempt intensities are

```math
a_A(S)=\lambda[1-p(h,L)],\qquad
a_D(S)=\delta\bigl(|\mathcal D_s(S)|+|\mathcal D_f(S)|\bigr).
```

The next-event probabilities are $\lambda p/\nu$ for a buffered arrival, $a_A/\nu$ for an arrival attempt, $\delta|\mathcal D_0|/\nu$ for an ordinary departure, and $a_D/\nu$ for a departure attempt. Their sum is one.

For any state function $f$, define two transition-rate operators. Each weights the destination value by the rate of the event leading to it:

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

For a successful departure attempt the whole event changes residuals by $L_r(\Phi_D(S,i))-L_r(S)$, including the initial release. For a successful arrival attempt use $L_r(\Phi_A(S,d))-L_r(S)$. Add these changes times their event rates to obtain the live-event drift. Failed attempts are stopping events; no failed allocation candidate is applied.

## 4 Time, utilisation, and arrivals within an allocation interval

Let $\theta$ be time to the next full recomputation attempt, triggered by either event type. Define

```math
T(S)=\mathbb E_S[\theta],\qquad
Q_r(S)=\mathbb E_S\!\left[\int_0^\theta u_r(X(s))\,ds\right],
\qquad
u_r(S)=C_r(S)/R_r.
```

Both have units of time. Integrate the pre-event allocation up to the terminal event; the allocation following that attempt belongs to the next interval if it succeeds.

Condition on the exponentially distributed next-event time, whose mean is $1/\nu(S)$, and its event class. Ordinary events continue; either attempt ends the interval. Hence

```math
\boxed{\nu(S)T(S)=1+(\Omega T)(S),\qquad
\nu(S)Q_r(S)=u_r(S)+(\Omega Q_r)(S).}
```

The reference vector is part of each destination state in these equations.

#### Finiteness and bounds

From any live state, $N+1$ consecutive arrivals without departures must trigger an attempt. Before that attempt, each next event is an arrival with conditional probability at least $\rho=\lambda/(\lambda+N\delta)$. Each block of at most $N+1$ events therefore has conditional probability at least $\rho^{N+1}>0$ of reaching an attempt. Every holding time has mean at most $1/\lambda$, giving

```math
\frac1{\nu(S)}\le T(S)\le\frac{N+1}{\lambda\rho^{N+1}}<\infty,
\qquad 0\le Q_r(S)\le T(S).
```

An earlier departure attempt can only shorten this time. The lower bound is the time to the first event. The block bound establishes finiteness, not a useful numerical estimate. The finite interval equations have unique solutions. With $M=\mathrm{diag}(\nu)-\Omega$ as a matrix on live states, $T=M^{-1}\mathbf1$ and $Q_r=M^{-1}u_r$.

#### Arrival accounting at the terminal event

Let $e_A(S)$ be the probability that the next attempt is arrival-triggered. Conditioning on the next event gives

```math
\nu(S)e_A(S)=a_A(S)+(\Omega e_A)(S).
```

Every arrival before the terminal event is buffer-served; the terminal event contributes one further arrival precisely when it is arrival-triggered. Stopping the compensated Poisson arrival count is valid because $\mathbb E\theta<\infty$. Thus

```math
\boxed{A_{\mathrm{buf}}(S)=\lambda T(S)-e_A(S).}
```

Equivalently $\nu A_{\mathrm{buf}}=\lambda p+\Omega A_{\mathrm{buf}}$. Departures that replenish the buffer are represented in the state evolution.

## 5 Applied task changes at full attempts

For a successful arrival attempt, count the newcomer with old allocation zero:

```math
C_{A,+}(S,d)=g_{\mathrm{new}}'
+\sum_{i\ \mathrm{incumbent}}[g_i'-g_i]_+,\qquad
C_{A,-}(S,d)=\sum_{i\ \mathrm{incumbent}}[g_i-g_i']_+,
```

Here $g_i'$ is the newly computed count and $[x]_+=\max(x,0)$. For a successful departure attempt, compare allocations only on survivors:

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
\nu(S)V_\pm(S)=(\Omega V_\pm)(S)+r_\pm(S).
```

A failed allocation candidate incurs no applied recomputation operations, but its computation is counted. At a departure failure, the user's departure has already occurred; no further changes or shutdown operations after stopping are included.

## 6 First service-guarantee failure and finite lifetime

Start from a valid post-initialisation state $S_0$. Let $\dagger$ be absorbing failure, and let $\zeta$ be the first event time at which a triggered full PDRF calculation has $k<1$. This includes both trigger types. Observe allocations on $[0,\zeta)$.

A buffer-served arrival is not followed by a hypothetical static-PDRF test: it already receives positive feasible service. A trigger itself is not failure. A failed full PDRF calculation need not imply physical infeasibility of one task per user under another allocation. If initialisation fails, lifetime is zero; otherwise initialisation costs are separate.

#### Almost-sure absorption

Whatever successful recomputations occur, $N+1$ consecutive arrivals with no departures must force failure: more than $N$ positive-service users cannot fit. The conditional event-block probability is at least $\rho^{N+1}$ from Section 4, uniformly over the reference-augmented live states. Therefore

```math
\Pr_S(\zeta<\infty)=1,\qquad
\frac1{\nu(S)}\le\mathcal T(S):=\mathbb E_S[\zeta]
\le\frac{N+1}{\lambda\rho^{N+1}}<\infty.
```

This does not require independent blocks. The same block argument bounds event-count tails geometrically and establishes finite second moments. The lower bound uses the first event time, since a departure may trigger failure.

#### Generator, moments, and survival

For a live-state function $f$, define the generator $G$, which describes continuation among pre-failure states while allowing probability to leave at failure:

```math
Gf=\Omega f+\Gamma f-\nu f.
```

All arrival and departure destinations, including reset references, are included through the two operators. Define failure intensities

```math
b_A(S)=\lambda\sum_{d\in\mathcal F_A(S)}\pi(d),\qquad
b_D(S)=\delta|\mathcal D_f(S)|,\qquad b=b_A+b_D.
```

Transitions to failure have zero continuation, and $G\mathbf1=-b$. Conditioning on the first event gives

```math
\nu(S)\mathcal T(S)=1+(\Omega\mathcal T)(S)+(\Gamma\mathcal T)(S),
```

and, for $\mathcal T_2(S)=\mathbb E_S[\zeta^2]$,

```math
\nu(S)\mathcal T_2(S)=
2\mathcal T(S)+(\Omega\mathcal T_2)(S)+(\Gamma\mathcal T_2)(S).
```

Because absorption occurs from every reachable live state, $-G$ is invertible:

```math
\mathcal T=(-G)^{-1}\mathbf1,\qquad
\mathcal T_2=2(-G)^{-2}\mathbf1,\qquad
\mathrm{Var}_S(\zeta)=\mathcal T_2(S)-\mathcal T(S)^2.
```

Let $e_S$ be the row vector selecting the initial state and $\mathbf1$ the column vector of ones. The matrix exponential $e^{Gt}$ gives the pre-failure transition probabilities. Survival and failure density are

```math
s_S(t)=\Pr_S(\zeta>t)=e_S e^{Gt}\mathbf1,\qquad
f_S(t)=e_S e^{Gt}b.
```

The probabilities of eventual failure at an arrival or departure are respectively

```math
F_A=(-G)^{-1}b_A,\qquad F_D=(-G)^{-1}b_D,\qquad
F_A+F_D=\mathbf1.
```

The state system can be too large to enumerate in practice; finiteness supplies an exact characterisation, not an implementation requirement.

## 7 Lifetime utilisation, counts, and operations

Let $\mathcal Q_r(S)$ be expected accumulated utilisation up to $\zeta$. The lifetime first-event equation replaces the constant $1$ by $u_r(S)$, so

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

$Y_{r,S}(t)/D_S(t)$ is pooled duration-weighted utilisation across independent runs; $\mathcal Q_r(S)/\mathcal T(S)$ is its complete-lifetime counterpart. Neither is the expected individual-run ratio. Include only actual pre-failure operating duration, without post-failure idle time.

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

There is exactly one final failed attempt. Expected full attempts are $\mathcal N+1$, split as $\mathcal N_A+F_A$ and $\mathcal N_D+F_D$ by trigger. The lifetime arrival identity is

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

## 8 Combining allocation intervals

Let $\mathcal E$ be reachable post-initialisation and successful post-recomputation states, including their references. For destination $S'\in\mathcal E$, let $J_{S'}(x)$ be the probability that the next full attempt succeeds and produces $S'$, starting from intermediate state $x$. First-event conditioning gives

```math
\nu(x)J_{S'}(x)=(\Omega J_{S'})(x)
+\lambda\sum_{d\in\mathcal C_A(x)}
\pi(d)\mathbf1_{\{\Phi_A(x,d)=S'\}}
+\delta\sum_{i\in\mathcal D_s(x)}
\mathbf1_{\{\Phi_D(x,i)=S'\}}.
```

Define $P(S,S')=J_{S'}(S)$. Its row sum is one minus the probability that the next attempt fails. From an initial row distribution $\eta$ on $\mathcal E$, expected numbers of interval starts are

```math
\omega=\eta+\omega P=\eta(I-P)^{-1}.
```

Almost-sure failure with finite expected event count makes the inverse well defined. $\omega$ gives the expected number of visits to each post-allocation state before failure. Interval quantities aggregate as follows:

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

Both trigger types end intervals. The last interval ends in failure.

## 9 Rolling utilisation on surviving windows

For a window of duration $W$ completed at time $t\ge W$ before failure,

```math
\bar u_r(t;W)=
\frac1W\int_{t-W}^t u_r(X(s))\,ds
=1-\frac1{WR_r}\int_{t-W}^t L_r(s)\,ds,
\qquad t<\zeta.
```

For its expectation among runs surviving to the window endpoint, let $\mathrm{diag}(u_r)$ be the diagonal matrix of live-state utilisation values. Then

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

The integrand first reaches the state at time $s$, weights its utilisation, and then requires survival from $s$ to $t$. This is explicit conditioning of a measurement on a completed pre-failure window; it does not alter the arrival process or restart failed runs. Report survival probability $s_S(t)$ alongside this conditional utilisation, since the surviving runs can be a selected subset.

For unconditional stopped-horizon utilisation, use $Y_{r,S}(t)$ and $D_S(t)$ from Section 7. Replacing a conditional residual expectation by an unconditional one would mix different observation conventions.


