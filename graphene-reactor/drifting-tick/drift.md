# Drifting Tick · When the reserve changes the clock

[Open the experiment](Drifting-Tick.html) · [Proof checker](drift.py) · [Coupled discharge](drain.py) · [Revised controller](retimed.sv)

**A correct save can preserve a wrong answer.** Give the sensor a 150 µF reserve in [One More Tick](../one-more-tick/hold-up.md). The power budget works. Now suppose its sampling oscillator becomes just one part per million faster for each volt the protected input loses. On one legal pulse that makes tick two about 3.297 ns early. The old chip saves E for a true M. Another pulse defeats the revised logic too.

The slope is invented. The following timing bounds are deductions about the detector, independent of whether a component has that slope.

## What changes

Use the [21-group arithmetic decoder](../no-tables/arithmetic.md) with the first sample on a $2^{22}$ grid and the second on a $2^{23}$ grid. The first clock period $P$ lies in $[0.1438844,0.1438886]$. A pulse has one delay in $[0,0.08]$. Each analog observation has independent error in $[-e,e]$, initially $e=0.053$. Then round to nearest, ties to even. No clipping. The clock is hidden from the decoder. **Keep tick one at $P$ and move only the second aperture to $2P+h$.** The original clock uncertainty already consumes most of the margin. The pulse, delay and sensor response continue through a supply cut at tick one.

Scale one pulse interval to 100 ms. One full gap is about 14.39 ms. The table brackets the first worst-case failure in each direction. The inside number works for every modeled history. The outside number has a specific failure. All intervening shifts back to zero on the inside are covered.

| Rule | Earlier, works through | Earlier, wrong at | Later, works through | Later, wrong at |
| --- | ---: | ---: | ---: | ---: |
| As built | 73.267 ps | 73.268 ps | 261.982 ps | 261.983 ps |
| Revised | 485.747 ps | 485.748 ps | 261.982 ps | 261.983 ps |

The brackets are 0.001 ps wide. This precision describes a mathematical boundary in the model. It makes no claim about time resolution on a board. For another scale multiply the time bounds by the new interval divided by 100 ms, assuming the entire pulse and response scale with it.

For a fixed cycle count over the gap, let $g$ denote the undisturbed gap in seconds and $\Delta$ the signed time shift in seconds. The **mean** frequency change is $-\Delta/(g+\Delta)$. A fast clock reaches the count early. The original limits are about **5.09 parts per billion fast** and **18.21 ppb slow**. The revised fast limit is about **33.76 ppb**. For a conservative bound across all periods use the longest gap, 14.38886 ms, in that conversion. A brief change in instantaneous rate matters through its integrated phase. A missing cycle, reset, disturbed first sample or changed analog delay needs a separate model.

## A one-count collision

The following histories use extreme errors, positive then negative for M, negative then positive for E. P and delay are in pulse intervals.

| Shape | P | Delay | I | J at zero shift | Shift in ps | New J |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M | .1438844 | .07883566582376553176 | 1153933 | 5432423 | −73.268 | 5432422 |
| M | .1438844 | .07883599588252921063 | 1153929 | 5432416 | −485.748 | 5432415 |
| E | .14388443751952431399 | .08 | 1153926 | 5432409 | +261.983 | 5432410 |
| M | .1438844 | .07883624342 | 1153926 | 5432410 | +261.983 | 5432410 |

The last two rows have the **same signed shift and identical full digital records**. A deterministic reader of just those records must be wrong on at least one. That sets a limit even if all 45 input bits are kept. It also limits symmetric robustness. Extra timing information, a different observation, less analog uncertainty or permission to abstain changes the question.

## The calculation over continuous inputs

For the two four-slice profiles and first-order sensor use the [response decomposition](../between-ticks/reachable.md#continuous-model). Each slice lasts 7/80, the middle two are identical and the time constant is 1/5. M has outer rate 0.8 and inner rate 1.2. E interchanges those rates. Write $X=\exp(5P)$, $u=\exp(5\delta)$ for delay $\delta$, $t=u/X$ and $z=t/X$. Let $l,r$ be the clock exponentials at the two endpoints. Put $L=\exp(0.4)$, $c=0.4$, $a=\exp(7/16)$, $p=c(2+a)$, $q=c(3-a)$, $j=ca^3$ and $f=q+j$.

For a row of first codes $A$ through $B$ with second-code threshold $K$, let $v_-=(A-1/2)/2^{22}-e$ and $v_+=(B+1/2)/2^{22}+e$. Inverting the first aperture gives these outward bounds.

$$
t_M\le U=\min(L/l,\max(1-v_-/(2c),(3c-v_-)/p)),
$$
$$
t_E\ge V=\max(1/r,\min(1-v_+/(3c),(2c-v_+)/q)).
$$

If even $\min(3c(1-L/l),2c-qL/l)>v_+$, E cannot reach the row. Otherwise $z_E\ge Z=\max(V/r,V^2/L)$ since $z=t^2/u$. Also $1/r^2\le z_M\le U/l$.

The only new factor is $z'=z\exp(-5h)$. The code checks that the shifted aperture remains in the last two slices. For $-b\le h\le d$ the rising piece of M is lowest early, its falling piece is lowest late, and E is highest late. Hence

$$
M_2\ge\min(3c-pU\exp(5b)/l,\;2c+(j-p)\exp(-5d)/r^2),
$$
$$
E_2\le\max(2c-qZ\exp(-5d),\;3c-fZ\exp(-5d)).
$$

Check $2^{23}(M_2-e)>K-1/2$ using the lower bound and $2^{23}(E_2+e)<K-1/2$ using the upper bound. Strict inequalities cover ties. [The checker](drift.py) uses rational enclosures of exponentials on all rows, then evaluates each counterexample by directly integrating successive constant-rate slices. The browser pins the certified first codes and computes the second reading with floating-point arithmetic for exploration. Use Python to resolve rounding boundaries.

## The new partition

Keep the special bottom row, the six high rows, the 21 possible groups and the two-bank image width. For the other 14 rows start at $x=0$ and emit lower first code $1153926+x$ with cutoff $5432410+\lfloor(221x+109)/128\rfloor$. Advance by

$$
x'=\begin{cases}
2x+1 & x<7,\\
\lfloor(15x+5)/8\rfloor & 7\le x<47,\\
\lfloor117x/32\rfloor-74 & x\ge47.
\end{cases}
$$

This shifts the boundary that previously broke first. Five bits still hold the group and the three persistent byte locations stay the same. The meaning of a group can change. **Never change decoders with work pending.** The two controllers are alternative designs with the same module name. Build them separately.

With the same generic synthesis settings the full sender went from 63 to 65 temporary flip-flops and from 2,677 to 3,354 generic cells. The revised controller passed 31,680 single-update fixture cases and the paired retry test. The memory, observer, clock and physical layout are outside these counts. Five bits of group state is a much narrower claim than five flip-flops for the entire chip.

## Give the clock some room

Reducing $e$ from 0.053 to **0.05299** makes both rules pass at least **740 ns early through 420 ns late**. These are conservative bounds. The change is only 0.00001 in normalized signal units, but several first-code cells near the contact stop admitting one of the shapes. Validate that bound on both observations, including gain, offset, settling and reference movement.

If the instantaneous rate stays within ±20 ppm of the original rate, the worst timing error from accumulating one gap is at most $14.38886\ \mathrm{ms}\,(20/999980)$. Allow another 50 ns of aperture uncertainty. The total is under **337.784 ns**. This is a candidate allocation while power is valid. It does not certify a particular oscillator.

## Coupling the reserve and the clock

For a hypothetical sensitivity $\beta$ per volt of drop and rail $V(t)$ from [the capacitor model](../one-more-tick/hold-up.md), solve

$$
T+\beta\int_0^T(3.3-V(t))\,dt=g .
$$

Each load gives a linear voltage ramp with its own instantaneous resistive step. Integrate trapezoids up to the second trigger, change the length of the wait and then budget conversion, both writes and readback. The calculation assumes an independent schedule for those operations. Within the tested brackets the rate stays positive, so integrated phase increases and bisection gives a unique crossing. [The replay](drain.py) checks 42 combinations and three pulse examples. With +1 ppm/V, the revised rule rescues the first M example while both rules fail on the second M. With −1 ppm/V, both fail on E.

## Unresolved

The late collision limits symmetric robustness. We have no optimality claim for early shifts alone. A practical sensor would also need to establish its signal and timing bounds independently before a saved label could be trusted.
