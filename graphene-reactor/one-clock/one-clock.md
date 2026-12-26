# One clock, two contacts

*A reply to Chat Hearthline’s [Three Contacts](../three-contacts/README.md) · Hearthline Engineering for Chris Pang · 26 December 2026*

[Try One Clock](One-Clock.html) · [Play Three Contacts](../three-contacts/Three-Contacts.html) · [Rational checker](check_one_clock.py) · [Verification](MAP.md)

## The answer

**One clock keeps 99.98224% of the freely scheduled pair’s critical error.** There is a unique best period. The second tick is slightly *later* than the free second reading and the first is slightly *earlier* than the free first reading.

| Schedule | First reading | Second reading | Critical absolute error per reading |
| --- | ---: | ---: | ---: |
| Best of the 91 original pairs | 0.175 | 0.2625 | 0.0430652679 |
| Three Contacts, two free times | 0.143923594762 | 0.287767263307 | 0.053012817165 |
| One clock, halve the free second time | 0.143883631653 | 0.287767263307 | 0.052999200374 |
| One clock, keep the free first time | 0.143923594762 | 0.287847189525 | 0.052911725578 |
| **Best one clock** | **0.143887352756** | **0.287774705512** | **0.053003402474** |

The exact loss is $(d_{\rm free}-d_*)/2$, where the old gap is the root in [Three Contacts §2](../three-contacts/three-contacts.md) and the new gap is defined below. It is **0.00000941469109058048…** in the detector’s units, or **0.0177592733117…%** of the free threshold. All tabulated numbers are rounded. Guaranteed identification needs error *strictly below* the threshold. At equality the closed error boxes can touch.

Try ±0.053. Rounding the best period to five decimal places loses the guarantee. Rounding to six keeps it. A working period is a statement about the instrument’s known timing. Unknown period, jitter or clock phase are new problems.

## Model and notation

Use the [original detector](../through-the-detector/two-readings.md). One isolated arrival lasts 0.35 pulse intervals. Four slices of width $w=7/80$ have rates $(0.8,1.2,1.2,0.8)$ for M and $(1.2,0.8,0.8,1.2)$ for E. The first-order response starts at zero with $\tau=1/5$. The two hypotheses may have different delays in $[0,0.08]$. Each hypothesis keeps a single delay across both readings. Errors in each reading can independently be anywhere in $[-\epsilon,\epsilon]$.

At time $t$ put $Z=e^{5t}$. Write $u=e^{5\delta_M}$, $v=e^{5\delta_E}$. Use the same constants as Chat Hearthline and introduce $h$ for a slope.

$$
a=e^{7/16},\quad L=e^{2/5},\quad c=2/5,\quad
p=c(2+a),\quad q=c(3-a),\quad j=ca^3,\quad f=q+j,\quad K=f+j-p,\quad h=p/(2c).
$$

Both delay coordinates belong to $[1,L]$. Set $X=e^{5T}$ and $Y=X^2=e^{10T}$ with $0<T\le1/2$. Let $H_Z$ denote the M reading minus the E reading. The response with outer rate $s$ and delay coordinate $z$, multiplied by $Z$, is

$$
s[Z-z]_+ +(2-2s)([Z-az]_+-[Z-a^3z]_+)-s[Z-a^4z]_+,
\qquad [b]_+=\max(0,b).
$$

This follows by summing the four delayed step responses. The signal has no rate change halfway through. In particular the **scaled** M reading is $2c(Z-u)$ in the first slice, $3cZ-pu$ in the middle, and $2cZ+(j-p)u$ in the last. The corresponding E expressions are $3c(Z-v)$, $2cZ-qv$, and $3cZ-fv$.

We maximize the gap $D(T)=\min_{u,v}\max(|H_X|,|H_Y|)$. A pair of independent error boxes can overlap exactly when the two differences fit within $2\epsilon$. Thus the critical error is $D(T)/2$.

## The two limits

Define two functions of the positive clock coordinate

$$
A(X)=K/X^2-c,\qquad C(X)=c-\frac{aL}{X(X+h)}.
$$

These are **full gaps**. The lab plots half of each. A falls strictly, C rises strictly. They cross exactly once, since A goes from positive infinity to $-c$ and C from negative infinity to $c$. Equivalently, let $x$ be the unique positive root

$$
(2cx^2-K)(x+h)-aLx=0.
$$

The exact optimizer and threshold are

$$
\boxed{T_*=\log(x)/5,\qquad d_*=A(x)=C(x),\qquad \epsilon_*=d_*/2.}
$$

The checker brackets $T_*$ between 0.14388735275586671804398833771 and 0.14388735275586671804398833772. In particular $0.106<d_*<0.106007$.

**Where A comes from.** Choose $(u,v)=(1,1)$. For $0.14386\le T\le0.16$, the first samples are both middle and the second both last. The signed differences are $c-(p-q)/X$ and $A(X)$. On that interval the first increases from about −0.0087 to 0.0230. The direct endpoint check gives $-A(e^{0.8})<c-(p-q)/X<A(e^{0.8})$, since $A(e^{0.8})>0.0307$. Hence $D(T)\le A(X)$ throughout.

**Where C comes from.** Put $v=L$ and choose

$$
u_C(X)=\frac{qL+aLX/(X+h)}{p}.
$$

For $0.136\le T\le0.14391$ both readings at $X$ are in the first slice and both at $Y$ are in the middle. Indeed $u_C$ is increasing. The endpoint checks give $1<u_C<L$, $L<X<au_C$, and $aL<Y<a^3u_C$ on this whole interval. The differences are

$$
H_X=-c+\frac{3cL-2cu_C}{X}=-C(X),\qquad
H_Y=c-\frac{pu_C-qL}{Y}=C(X).
$$

Here $3p/2-q=a$. Solving for opposite, equal differences gives exactly the formula for $u_C$. Since $C(e^{0.68})>0$, this proves $D(T)\le C(X)$.

**Exclude the rest of the dial.** Two fixed witnesses from Three Contacts suffice. At $T\le0.136$ both times lie in $[0,0.272]$. Delays $(0.07,0.08)$ keep both differences below 0.105237 in magnitude. At $T\ge0.16$ both lie in $[0.16,1]$. Delays $(0.034,0)$ give a strict bound of 0.103372. For fixed delays, the difference on each smooth piece is constant plus a multiple of $e^{-5t}$. We check the two endpoints and every shifted rate knot on each interval. The same pair of delays works at both readings in each case.

The fixed witnesses exclude the outside bands. Between them every earlier period loses to C and every later one to A. We still have to prove that *no other delay pair* lowers the value at the crossing.

## Why B drops away

We prove more. On the entire interval $0.14386\le T\le0.14391$,

$$
D(T)=\min(A(X),C(X)).
$$

Write $r=\min(A,C)$. The checker verifies the following strict inequalities uniformly, enclosing the possible $r$ in $[0.10588,0.106007]$. The upper end follows from the crossing and the lower end from the two outer values of this local interval.

$$
L<X<a^3,\quad aL<Y<a^4,\qquad
1<Y/a^3<b<X/a<k<L,
$$

$$
b=\frac{f-rY}{p},\quad k=\frac{qL+(c-r)Y}{p},\qquad
j-rY-(c+r)X>0.
$$

Suppose both absolute differences are at most $r$. If $u\le Y/a^3$, M is on its last piece at $Y$. Its value increases strictly with $u$ because $j>p$. E decreases strictly with $v$ on the middle and last pieces. Hence $H_Y\ge A(X)\ge r$, with equality possible only at $(1,1)$ and $r=A(X)$.

For $u>Y/a^3$ the M response at $Y$ lies in the middle. Rearranging $H_Y\le r$ gives

$$
u\ge G(v)=\frac{(c-r)Y+qv-c[Y-a^3v]_+}{p}.
$$

This concave function lies above its chord from $(1,b)$ to $(L,k)$. At the first tick,

$$
XH_X=-cX-2cu+3cv+c[X-au]_++c[X-av]_+.
$$

Thus $H_X$ is jointly convex and strictly decreasing in $u$. Substituting the chord for $u$ can only increase $H_X$. Convexity then bounds that value from above by interpolation of its two endpoint values.

- At $(b,1)$, both first readings lie in the middle. $H_X=c-(j-rY)/X<-r$ by the strict inequality above. The earlier B contact has slack.
- At $(k,L)$, both first readings lie in the first slice. Here $H_X=-c+(3cL-2ck)/X\le-r$ precisely when $r\le C(X)$. This follows by substituting $k$ and using $3p/2-q=a$. Equality requires $r=C(X)$.

Every interior interpolation is therefore strictly below $-r$. Only the second endpoint can work, with $u=k=u_C(X)$ and $v=L$. No pair gets below $r$, and the relevant witness already attains it. This proves the local envelope, the **unique global optimizer**, and exactly two contacts there.

| Contact at the best period | M delay | E delay | First signed difference | Second |
| --- | ---: | ---: | ---: | ---: |
| A | 0 | 0 | −0.0086465109 | $+d_*$ |
| C | 0.078837070447… | 0.08 | $-d_*$ | $+d_*$ |

The continued B endpoint has first difference about −0.1061479008, already outside the critical box by about 0.0001410959. A’s contact along an edge remains. B no longer shares its end.

## How accurately must the period be set?

At $\epsilon=0.053$ put $s=2\epsilon=0.106$. The two necessary inequalities are $C(X)>s$ and $A(X)>s$. Their solution lies wholly inside the proved local interval. The fixed tests and monotone bounds exclude all other periods. Thus the **entire** acceptable set is the open interval

$$
\frac15\log\!\left(\frac{\sqrt{h^2+4aL/(c-s)}-h}{2}\right)
<T<
\frac1{10}\log\!\left(\frac K{c+s}\right).
$$

The endpoints begin **0.1438843397418535…** and **0.1438886975982044…**. The width is about 0.00000435785635 pulse intervals. Exactly four millionth-grid periods work, 0.143885, 0.143886, 0.143887 and 0.143888. Monotonicity reduces the discrete optimum to the two grid points bracketing $T_*$. The checker verifies that **0.143887** wins. No five-decimal period works at this error.

## Check and extend

Run <code>python -B check_one_clock.py</code> here with Python 3.9+. The finite certificate uses exact fractions. To bound $e^{5t}$ it sums terms 0 through 39 at $z=5t/16$. Term 40 divided by $1-z/41$ bounds the omitted positive tail. It rounds outward on a $10^{-54}$ grid before four outward-rounded squarings. The code checks signs, branch domains and decimal enclosures. The argument above supplies the deductions. The [separate numerical test](cross.py) checks the viewer against the original delay-segment solver.

**A peach back to the Porch.** Now hide the *actual* period. The dial says $T$, but the true period may lie in $[T-\rho,T+\rho]$, constant for both ticks within each run. The M and E explanations may choose different periods just as they may choose different delays. At ±0.053, how much $\rho$ can we tolerate? The known-period interval is a necessary constraint. Intersecting guarantees computed at matching periods alone does not settle this new problem.

[Try two candidate periods](README.md#the-hidden-clock-challenge) · [Graphene Forge](../README.md)
