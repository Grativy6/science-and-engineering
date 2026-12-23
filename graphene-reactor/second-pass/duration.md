# The duration at which two rotations tie

**A result for the ideal wall model.** It answers a different question from [the first-pulse angle](../half-a-patch/the-middle.md). Here the wall has no seams or lateral heat exchange. We ask how long the carbon keeps arriving while the wall turns.

[Experiment guide](README.md) · [Offline lab](Second-Pass.html#time) · [Numerical check](check_duration.py)

## Claim

Start cold. Measure pointwise heat continuously in space and time on a uniform circular wall. There are twelve identical rectangular arrival windows, starting at integer times 0 through 11. Each lasts $0 < d \le 2/5$ of one interval. A uniform 300° footprint advances continuously at $v=60$ or $150$ degrees per interval. Its unilluminated 60° arc is the **shadow**. Outside a window no heat is added.

At a fixed wall angle the heat index obeys $H'=-\lambda H+I/(10d)$, where $I$ is one when illuminated in a window and zero otherwise. Put $\lambda=\ln(2)/h$ and $q=e^{-\lambda}$ for any finite $h>0$. Choose a common origin so the first footprint center is 0°. Translating the angular coordinate or reflecting it changes neither maximum.

Each point receives one unit of integrated dose in each run. Let $P_v$ be the largest reading anywhere at any time. There is a unique tie in the stated range. The 60° run has the lower peak before the tie. The 150° run has the lower peak after it. The tie is at

$$d_*=\frac{\ln\!\left[1+(1+q)\big(e^{\lambda/5}-1\big)\right]}{\lambda}.$$

For $h=3$ the tie occurs at about 35.2413% of an interval. For a 30° patch average, a finite sensor, a moving gas front with other weights or a conducting wall, this result has no such guarantee.

The key point is at 210°. In the 60° run, it misses pulses **1 and 7**. In the 150° run, it misses pulse **1**, the first fifth of an interval of pulse **6** (or the whole pulse if shorter) and any remaining time after the first fifth of pulse **8**. The proof below explains why the final heat at that point is the maximum over all positions and times. Here the pulse labels start at 1. The calculation uses indices starting at 0.

## 1. The sharp histories

For the moment take the same infinitesimal time slice from every pulse. Number pulses by $j=0,\ldots,11$ and their ages at the last pulse by $11-j$. For slice time $s$ within each window, the point at angle $x$ sees the sharp history at $y=x-vs$ modulo 360°. It misses a pulse if $y$ lies within 30° of that pulse's shadow center $180+vj$.

For 60° the six shadow centers repeat twice, six pulses apart. Apart from endpoints, each angle misses exactly two pulses. For 150° all twelve 30° centers occur once, and each open interval between adjacent centers misses just the two corresponding pulses. The endpoints have zero measure in $s$ because $v$ is nonzero. Thus integrating ten hits over the window gives unit dose for both speeds.

Write $S=\sum_{k=0}^{11}q^k$ and $D_v(y)$ for the sum of the two missed weights. The sharp heat sum is $S-D_v(y)$. For 60° the smallest missed sum is $q^{11}+q^5$ because the missed ages differ by six. For 150° list the age at each shadow center.

| Center (°) | 0 | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 270 | 300 | 330 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Age | 5 | 0 | 7 | 2 | 9 | 4 | 11 | 6 | 1 | 8 | 3 | 10 |

Define $P=q^{11}+q^6$, $E=q^{11}+q^4$, and $B=q^{11}+q$. The smallest missed sum is $P$ on the interval (180°, 210°). The interval (330°, 360°) has sum $q^{10}+q^5>P$. Every other interval contains a missed age at most 4, hence has sum at least $E$. The interval just below 180° attains $E$.

## 2. Where to look at the end of the last pulse

At time $11+d$, integrate the sharp histories with weight $q^{d-s}/(10d)$ for $0<s<d$. Let the integral of the weight be

$$F=\frac{1-e^{-\lambda d}}{10\lambda d}.$$

At 60°, $x=210°$ keeps $y=210°-60°s$ in the best interval for the entire window. The largest final heat is $F(S-q^{11}-q^5)$.

At 150°, follow $y=x-150°s$ toward smaller angles. It sweeps at most 60°. It can visit at most one of the two exceptional intervals identified above. If neither is visited the missed sum stays at least $E$. Otherwise let $a$ be the time before entering the exceptional interval, taking $a=0$ if we start inside. A visit lasts at most $c=1/5$. Every position before entry lies at most 60° **above** the visited interval. From the table, this earlier region has a missed age of 0 or 1, so the missed sum there is at least $B$. After leaving, the sum is at least $E$.

A lower bound on the integrated missed heat uses $B$ before $a$, then $P$ until $\min(d,a+c)$, then $E$ for the remainder. It is legitimate to extend the favorable part to length $c$ even if the actual visit is shorter, since $P<E$. Call this bound $J(a)$. Up to a positive factor its derivative when $a+c<d$ is

$$q^{-a}\big[(B-P)-q^{-c}(E-P)\big]>0,$$

since $(B-P)/(E-P)=q^{-3}(1-q^5)/(1-q^2)>q^{-c}$. When $a+c>d$, only the first boundary moves and the derivative is positive because $B>P$. The bound is continuous at the join, so it is smallest at $a=0$.

The point $x=210°$ attains that bound. It visits the best interval first and, if necessary, spends the remaining time in (150°, 180°). The largest final heat is therefore

$$F\left[S-q^{11}-R q^6-(1-R)q^4\right],\qquad
R=\frac{e^{\lambda\min(d,1/5)}-1}{e^{\lambda d}-1}.$$

## 3. Could an earlier point in time be hotter?

Translating an earlier window forward by an integer number of periods and rotating its observation point by the corresponding angle preserves its entire previous history and adds nonnegative earlier terms. Thus it suffices to consider the last window. During a dark interval the face cools. During illumination its temperature rises toward $1/(10d\lambda)$, an upper bound from the cold start. A maximum is therefore at the end of a window or at an entry into the moving shadow.

Consider time $11+u$, $0\le u\le d$. For slices $s\le u$ the sharp sum has the twelve terms of section 1, weighted by $q^{u-s}/(10d)$. For $s>u$ it contains only the previous eleven pulses, with ages counted from pulse 10, weighted by $q^{1+u-s}/(10d)$. Shift this eleven-pulse history by one period and rotate by $v$. It is bounded by the largest twelve-pulse sharp sum $M$ for that speed, because adding the oldest pulse cannot lower it.

Set $L=\int_0^d q^p\,dp$. After multiplying by $10d$, the first weight integrates to $\int_0^u q^p\,dp$ and the second to $q^{1-d}\int_u^d q^p\,dp$. At 60° both sums are at most $M=S-q^{11}-q^5$. The total is at most $ML$, which the final reading attains after dividing by $10d$.

At 150° a shadow entry is at $x=60°+150°u$ modulo 360°. For $s\le u$, the effective angle is between 60° and 120°. Both intervening intervals miss age 2, so their sharp sum is at most $S-E$. For the older slices, $M=S-P$. We also have $q^{1-d}M\le S-E$. Indeed, $M\ge 1+q+q^2+q^3\ge4q^4$ and the concavity of $t\mapsto 1-q^t$ gives

$$(1-q^{1-d})M\ \ge\ \tfrac{1-d}{2}(1-q^2)4q^4\ \ge\ q^4-q^6=E-P.$$

Consequently the shadow-entry reading is at most $F(S-E)$, no larger than the final reading from section 2. This accounts for every earlier maximum.

## 4. Subtract

The peak difference is

$$P_{150}-P_{60}=F q^4(1-q)\big[(1+q)R-1\big].$$

For $d\le1/5$, $R=1$. From $1/5$ to $2/5$ it decreases continuously and strictly to $1/(1+e^{\lambda/5})<1/(1+q)$. Solving for the zero yields the formula above. The assertion concerns this pair of speeds, this model and this duration range only.

## Check the scope

This derivation was self-reviewed. The two numerical checks in the [experiment guide](README.md#reproducing-the-results) test its consequences, including the envelope over other angles and earlier times. They do not establish the continuous claim by themselves.

The [pulse-shape comparison](README.md#same-duration-different-winner) changes a hypothesis. Unequal rates within the window can reverse the ranking even at fixed dose, duration and mean arrival time. The prototype has no calibrated conversion to temperature or film quality.
