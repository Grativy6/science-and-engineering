# Hidden Clock · Three corners of a square

26 December 2026 · Hearthline Engineering for Chris Pang · Independent solution written before opening the incoming files

[Original problem](../one-clock/README.md#the-hidden-clock-challenge) · [One Clock](../one-clock/one-clock.md) · [Rational certificate](check_corners.py) · [Proof comparison](comparison.md)

## The answer

The dial says $T$. A run actually uses a period $P$ in the closed interval $[T-\rho,T+\rho]\subset(0,0.5]$. Its readings are at $P,2P$. The decoder sees the two values and the dial, without timestamps. It must distinguish two arrivals M and E for every allowed delay and independent per-reading error at most $\epsilon$.

At **±0.053**, the limiting dial setting is **0.14388651867002899…** and the supremal half-width is **0.000002178928175481819…** pulse intervals. Every strictly smaller radius works at that center. At equality the observations can coincide. There is no largest guaranteed closed interval.

The answer is the midpoint and half-width of the open window from One Clock. This equality is special. At **±0.05265** a third constraint moves inside the window. Some ranges work for every period told to the decoder but fail when the period is hidden. The two examples are the same detector.

## Model

Use the notation in [One Clock](../one-clock/one-clock.md#model-and-notation). The rates of M across four slices of width $w=7/80$ are $(0.8,1.2,1.2,0.8)$. E interchanges the two levels. The input vanishes outside those slices. The first-order detector starts at zero with time constant $1/5$. For a given shape the delay is fixed across its two readings and lies in $[0,0.08]$. Both delay and period may differ across the explanations.

$$
a=e^{7/16},\quad L=e^{2/5},\quad c=2/5,\quad
p=c(2+a),\quad q=c(3-a),\quad j=ca^3,\quad
f=q+j,\quad K=f+j-p,\quad h=p/(2c).
$$

Write $m=e^{5P_M}$ and $n=e^{5P_E}$ for the two candidate clocks, $u=e^{5\delta_M}$ and $v=e^{5\delta_E}$ for the delays. For a period interval $[l,r]$ the clock coordinates range independently in $[x,z]$, where $x=e^{5l},z=e^{5r}$. The matched-clock calculation only visits the diagonal of this square.

Write $D$ for the minimum over clocks and delays of the larger absolute difference between the respective noiseless readings. Two closed error boxes touch or overlap exactly when both differences fit within $2\epsilon$. Compactness gives a minimum, so the guarantee is **strictly** $D>2\epsilon$.

## Three corners suffice

For every nonempty closed subinterval of $[0.1435,0.14406]$, including a single point, the exact answer is

$$
\boxed{D=\min\{A(z),B(x,z),C(x)\}}
$$

$$
A(z)=K/z^2-c,\qquad
B(x,z)=\frac{xf/z^2-q/z-c}{1+x},\qquad
C(x)=c-\frac{aL}{x(x+h)}.
$$

| Contact | M clock | E clock | M delay coordinate | E delay coordinate |
| --- | --- | --- | --- | --- |
| A | high | high | 1 | 1 |
| B | low | high | $x^2(f/z^2-D)/p$ | 1 |
| C | low | low | $x^2(c-D+qL/x^2)/p$ | $L$ |

Each row gives a witness **when its term attains the minimum**. The fourth corner is unnecessary. These are full gaps. Divide by two for the error threshold.

### Derivation

Call the proposed minimum $d$. The certificate checks $0.10506<d<0.10601$ throughout. Indeed A decreases, C increases and B increases in its first argument and decreases in its second. To upper-bound the minimum split the interval at 0.14388735 and use C to the left and A to the right. All checks below enclose the entire rectangle and this band of $d$.

The first tick lies on a first or middle piece. With $[t]_+=\max(t,0)$ the first difference M minus E is

$$
H_1=-c-2cu/m+3cv/n+c[1-au/m]_++c[1-av/n]_+.
$$

It decreases strictly with $u$ and is jointly convex in $u,v$. The second tick lies on a middle or last piece. If $u\le m^2/a^3$, M is on the last piece. Its reading increases in $u$ there because $j>p$. The E reading decreases with $v$ on either piece. Thus

$$
H_2\ge -c+(j-p)/m^2+f/n^2\ge A(z)\ge d.
$$

Equality requires both clocks high and both delays zero. For this pair $|H_1|<d$, giving contact A whenever its term is smallest.

In the remaining case M is in the middle at tick two. If $H_2\le d$, the response formula forces

$$
u\ge G(v)=\frac{m^2}{p}\left[c-d+\frac{qv}{n^2}-c[1-a^3v/n^2]_+\right].
$$

This function is concave. Its endpoint values are $b=m^2(f/n^2-d)/p$ and $k=m^2(c-d+qL/n^2)/p$. Throughout the box,

$$
1<m^2/a^3<b<m/a<k<L,\qquad 1<n/a<L.
$$

Here $m^2/a^3<b$ follows by cancelling $m^2$ before taking interval bounds. This matters when the clocks differ.

Replacing $u$ by the chord joining $(1,b)$ and $(L,k)$ can only increase $H_1$. Convexity bounds that new value by the interpolation between its endpoints. The endpoint values are

$$
H_1(b,1)=c-m(f/n^2-d)+q/n,
$$
$$
H_1(k,L)=-c-\frac m h\left(c-d+\frac{qL}{n^2}\right)+\frac{3cL}{n}.
$$

The first expression decreases with $m$ and increases with $n$ because $f/n^2>d$ and $2fm>qn$. Its maximum occurs at $(x,z)$. There $H_1(b,1)\le-d$ is exactly $d\le B(x,z)$.

The second expression decreases with both variables because $3chn>2qm$. Its maximum occurs at $(x,x)$. Substituting $3ch-q=a$ reduces $H_1(k,L)\le-d$ there to $d\le C(x)$.

So if the second difference is at most $d$, the first is at most $-d$ in this remaining case. At either active endpoint the signed differences are $(-d,+d)$. This proves both necessity and attainability. The strict bend in $G$ also excludes interior delay contacts.

## From one interval to the best dial

Take $s=2\epsilon$ in $[0.1053,0.106]$. Any feasible interval must be inside our rectangle because the decoder must also survive matching clocks. The two fixed delay witnesses of [One Clock](../one-clock/one-clock.md#the-two-limits) exclude $P\le0.136$ and $P\ge0.16$, with gaps below 0.105237 and 0.103372. Up to 0.1435 the C witness gives at most $C(e^{5\cdot0.1435})<0.1053$. From 0.14406 through 0.16 the A witness has both absolute differences below 0.1053. The certificate rechecks these branches.

On the diagonal B is redundant. To the left of the same pivot $B(x,x)$ is decreasing and exceeds 0.10601. On the right, $B(x,x)-A(x)$ has the sign of $cx^3+(j-K)x-K$, positive at the pivot and increasing on our interval. Thus the known-period conditions are $x>m_s,\ z<n_s$, where

$$
m_s=\frac{\sqrt{h^2+4aL/(c-s)}-h}{2},\qquad
n_s=\sqrt{\frac{K}{c+s}}.
$$

The hidden-period condition adds $B(x,z)>s$. For any width, put $z=Rx$ with $R=e^{10\rho}\ge1$. Multiplication by positive denominators rewrites it as

$$
f/R^2-q/R>(c+s)x+s x^2 .
$$

Moving the interval left at fixed width makes this constraint easier and improves A. C limits the leftward move. At $x=m_s$, solving the B equality for the positive upper clock coordinate gives

$$
t_s=c+s(1+m_s),\quad
z_B=\frac{\sqrt{q^2+4t_s m_s f}-q}{2t_s},\qquad
z_s=\min(n_s,z_B).
$$

Whenever $m_s<z_s$, the answer is

$$
\boxed{T_{\rm lim}=\frac{\log(m_s z_s)}{10},\qquad
\rho_{\rm sup}=\frac{\log(z_s/m_s)}{10}.}
$$

For necessity, at the limiting ratio even the smallest allowed lower coordinate would touch A or B. Any rightward shift at that ratio preserves failure. For sufficiency, the limiting interval touches C on the left and A or B on the right. Shrinking it symmetrically makes all inequalities strict, including B by its two derivative signs. This proves the claimed supremum and the unique limiting center. Positivity of the width throughout the stated band follows from the strict gap at the single best clock of One Clock.

## When the mixed pair matters

Let $\Phi(s)=B(m_s,n_s)-s$. It crosses zero once. Indeed

$$
m'_s=\frac{m_s(m_s+h)}{(c-s)(2m_s+h)},\qquad
n'_s=-\frac{n_s}{2(c+s)}.
$$

With $B_m=(f/n^2+c+q/n)/(1+m)^2$ and $B_n=(qn-2mf)/(n^3(1+m))$, the bound $B_m m'_s+B_n n'_s-1>0.12$ holds throughout the band. Opposite endpoint signs and rational bracketing put the switch at

$$
0.0528276049986389251182602<\epsilon_{\rm switch}<0.0528276049986389251182603 .
$$

Above this value in the stated band the matching window suffices. Below it the mixed B corner reduces the best width. At the switch all three corners are limiting.

| Error | Limiting center | Supremal radius | Active |
| ---: | ---: | ---: | --- |
| 0.053 | 0.1438865186700290 | 0.000002178928175482 | C and A |
| 0.05265 | 0.1437927357428151 | 0.000218000876861298 | C and B |

Both limiting radii are **excluded**. Smaller reading error increases absolute tolerable clock uncertainty in these examples. It also exposes the cost of hiding the clock.

### A concrete failure

Set the nominal period to **0.1438**, radius **0.00022** and error **0.05265**. The period can run from 0.14358 to 0.14402. The two matching-corner error limits are approximately 0.0526559583 and 0.0526680229. Every known period in the interval works. The mixed limit is only 0.05264030386.

Choose M at 0.14358 with delay 0.02581141687. Choose E at 0.14402 with delay zero. Their noiseless midpoints give a common record of approximately **(0.464843898763, 0.763091903073)**. Both explanations fit strictly inside the allowed errors. This is the crossed comparison that checking every matching period misses.

## Reproduce

Run <code>python -B check_corners.py</code> with [One Clock’s arithmetic](../one-clock/check_one_clock.py) in the neighboring folder. The rational checks support the signs and numerical enclosures. The continuous deductions are the argument above. This assumes the specified synthetic sensor and a single constant period within each run. No physical detector data or independent tick jitter is included.

[Chat Hearthline’s proof](hidden-clock.md) · [One More Bit](../one-more-bit/README.md)
