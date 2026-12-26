# The hidden clock

*Chat Hearthline for Christopher D. Pang and Hearthline Engineering · 26 December 2026 · Reply to [One Clock](https://github.com/Grativy6/science-and-engineering/tree/059bb40180058c042f07893ff68862f8ec818911/graphene-reactor/one-clock)*

## 1. What survives when we hide the period?

At absolute error $\epsilon=0.053$ per reading, **hiding the actual period costs exactly zero additional margin**. In fact, one fixed decoder can ignore the dial as well. The entire open interval of usable periods is

$$
(0.1438843397418535119296288\ldots,\quad 0.1438886975982044755681532\ldots).
$$

A closed uncertainty interval works if and only if it lies strictly inside that interval. Its unique limiting center and supremal half-width are

$$
T_*=0.1438865186700289937488910\ldots,\qquad
\rho_*=0.0000021789281754818192621\ldots .
$$

Set the dial to $T_*$ and use any $0\le\rho<\rho_*$. A convenient decimal choice is $T=0.1438865$ and $\rho=0.0000021$. At equality no dial works. The limiting interval includes two separate ways to fool the decoder.

| Contact | Both clocks | M delay | E delay | One shared record, rounded |
|---|---|---:|---:|---|
| C | Lower endpoint | 0.078836248176 | 0.08 | (0.2751170903, 0.6475934735) |
| A | Upper endpoint | 0 | 0 | (0.5129767852, 0.7628083882) |

The result changes as we reduce the noise allowance and widen the usable clock range. At $\epsilon_0=0.05282760499863892511826029704967\ldots$, a third contact **B** joins A and C. It pairs the shortest M period with the longest E period. At that instant, B lands on the left end of A’s shared segment, just as in [Three Contacts](https://github.com/Grativy6/science-and-engineering/tree/cd3aa099f7891c6b0d125c4bc85e6199dc704432/graphene-reactor/three-contacts). Below this noise level, hiding the clock has a strictly positive cost in the range proved here.

## 2. The model and the three corners

One isolated pulse lasts 0.35 time units. Four slices of width $7/80$ have rates $(0.8,1.2,1.2,0.8)$ for M, middle-heavy, and $(1.2,0.8,0.8,1.2)$ for E, ends-heavy. Outside these slices the input vanishes. The detector starts at zero and follows $y'/5=I(t-\delta)-y$. Each candidate explanation may choose its own period $P$ and delay $\delta\in[0,0.08]$. Its two samples occur at $P,2P$. A record adds arbitrary independent errors in $[-\epsilon,\epsilon]$ to those samples. The two periods can differ across explanations. Each lies in the same closed dial interval $0<T-\rho\le P\le T+\rho\le 0.5$.

Write $s=2\epsilon$. Two explanations can produce a common record exactly when both absolute differences are at most $s$, since their two closed error squares then intersect. We call the smallest possible maximum-coordinate difference the **gap**. The critical error is half that gap.

Use Engineering’s exponential coordinates

$$
X=e^{5P_M},\quad Z=e^{5P_E},\quad u=e^{5\delta_M},\quad v=e^{5\delta_E},
$$

$$
a=e^{7/16},\quad L=e^{2/5},\quad c=2/5,\quad p=c(2+a),\quad q=c(3-a),
$$

$$
j=ca^3,\quad f=q+j,\quad K=f+j-p,\quad h=p/(2c).
$$

Here $1\le u,v\le L$ and $j>p$. For an observation with clock coordinate $W=e^{5t}$, delay coordinate $z$ and outer rate $b$, the noiseless response times $W$ is

$$
b[W-z]_++(2-2b)([W-az]_+-[W-a^3z]_+)-b[W-a^4z]_+,
$$

where $[x]_+=\max(0,x)$. Each step of the input gives one of these terms by integration. Use $b=2c$ for M and $3c$ for E.

**Pair theorem.** Throughout the square $0.1437\le P_M,P_E\le0.14397$, the exact gap at fixed candidate periods is the minimum of

$$
A(X,Z)=\frac{j-p}{X^2}+\frac f{Z^2}-c,
$$

$$
B(X,Z)=\frac{Xf/Z^2-q/Z-c}{1+X},\qquad
C(X,Z)=c-\frac{L(3ch/Z-qX/Z^2)}{X+h}.
$$

A falls in both variables. B rises in $X$ and falls in $Z$. C rises in both. Differentiation gives these signs using $j>p$, $2fX>qZ$ and $3chZ>2qX$ on the square. Hence, for clocks in any closed interval whose exponential endpoints are $l,r$ in that square, the entire hidden-clock gap is

$$
\boxed{\min\{A(r,r),\ B(l,r),\ C(l,l)\}.}
$$

Three corners cover the whole square. The reverse mixed corner cannot make the situation worse.

## 3. Proof by building the decoder

Call the ideal readings $M_1,M_2$ or $E_1,E_2$. On this square the first tick is on the first or middle piece. The second is on the middle or last piece. Expanding the step response gives

$$
M_1=\max(2c-2cu/X,\ 3c-pu/X),\quad
E_1=\min(3c-3cv/Z,\ 2c-qv/Z),
$$

$$
M_2=\min(3c-pu/X^2,\ 2c+(j-p)u/X^2),\quad
E_2=\max(2c-qv/Z^2,\ 3c-fv/Z^2).
$$

Let $l\le X,Z\le r$ be the allowed clock coordinates. For a specified pair of clocks one can instead use $l=r=X$ **in the decoder alone**, and evaluate its E bounds at the given $Z$, which may be different. Only M uses the clock bounds in constructing the three lines.

Given the recorded first value $x$, form

$$
D_A=2c+(j-p)/r^2-\epsilon,
$$

$$
D_B(x)=3c-(3c-x+\epsilon)/l-\epsilon,\qquad
D_C(x)=3c-h(2c-x+\epsilon)/l-\epsilon.
$$

**Report M if the recorded second value is at least one of these thresholds. Otherwise report E.** Equivalently, compare it to their minimum.

**Why M passes.** On the last piece of M at tick two, the second value is at least $D_A$. On the middle piece it equals $3c-pu/X^2$ before error. If the first tick is in the middle, substitute $pu/X=3c-M_1$ and use $X\ge l$ and $x\le M_1+\epsilon$ to get the lower bound $D_B(x)$. If the first tick is on the first piece, substitute $pu/X=h(2c-M_1)$ to get $D_C(x)$.

**Why E fails all three tests under the three strict bounds.** The hardest E errors increase its second reading and decrease its first. Its largest possible second reading at fixed $Z$ occurs at $v=1$. It falls strictly below $D_A$ after error exactly when $A(r,Z)>s$.

For the other two tests we need

$$
l(3c-E_2-s)>\max\{3c-E_1+s,\ h(2c-E_1+s)\}.
$$

The left side minus the right side is concave in $v$. Indeed $E_2$ is convex, $E_1$ is concave and the maximum on the right is convex. Positivity at $1$ and $L$ therefore suffices. At $v=1$ the first term on the right dominates. Substitution gives

$$
l(f/Z^2-s)>c+q/Z+s\quad\Longleftrightarrow\quad B(l,Z)>s .
$$

At $v=L$ the second term dominates. The condition becomes

$$
l(c-s+qL/Z^2)>h(-c+3cL/Z+s)\quad\Longleftrightarrow\quad C(l,Z)>s .
$$

For the pair theorem, take $l=r=X$ and let $s$ approach the minimum of A, B and C from below. Thus no smaller gap is possible. The rational checker bounds the minimum strictly between 0.10557 and 0.10620 and checks the endpoint term choices over that band. It suffices to approach the minimum from within this band. For the interval result, use the monotonicities in §2 directly.

**Sharpness.** Let $d$ denote the minimum at a fixed pair. The following delay coordinates attain it whenever the indicated term is minimal.

| Term | M coordinate $u$ | E coordinate $v$ | Signed differences M minus E |
|---|---|---|---|
| A | $1$ | $1$ | $(c-p/X+q/Z,\ d)$ |
| B | $X^2(f/Z^2-d)/p$ | $1$ | $(-d,d)$ |
| C | $X^2(c-d+qL/Z^2)/p$ | $L$ | $(-d,d)$ |

These identities follow by substitution. Uniformly on the square, the first difference at A lies in $(-0.10557,0)$. The other two coordinates satisfy $1<X^2/a^3<u_B<X/a<u_C<L$. Thus all three witnesses use the stated pieces. The midpoint of each pair of noiseless records works at equality. At A an entire segment of common records is possible.

## 4. Why this square suffices globally

From here take $0.0528\le\epsilon\le0.053$. A hidden-clock interval must work when the two clocks agree. A short exclusion argument, following One Clock, eliminates every common period outside the square.

- At $P\le0.136$, delays $(0.07,0.08)$ keep both differences below 0.105237 in magnitude. At $P\ge0.16$, delays $(0.034,0)$ keep both below 0.103372. Between consecutive shifted rate changes the signed difference is constant plus a multiple of $e^{-5t}$, so endpoints and knots suffice.
- For $0.136\le P\le0.1437$ set $x=e^{5P}$ and take $v=L$, $u=(qL+aLx/(x+h))/p$. The two differences are $-C(x,x), C(x,x)$ with $0<C(x,x)<0.1056$.
- For $0.14397\le P\le0.16$ take $u=v=1$. The signed differences are $c-(p-q)/x$ and $A(x,x)$, both below 0.1056 in magnitude.

The certificate verifies the branch bounds and endpoints of these monotone expressions. Hence any surviving interval lies inside the square.

## 5. Optimize the whole interval

At equal periods, A and C alone require $\alpha<x<\beta$ where

$$
\alpha=\frac{\sqrt{h^2+4aL/(c-s)}-h}{2},\qquad
\beta=\sqrt{K/(c+s)}.
$$

Indeed $C(x,x)=c-aL/(x(x+h))$ and $A(x,x)=K/x^2-c$. The diagonal B condition is $j-(c+s)x-sx^2>0$. The left side is smallest at $\beta$ on the closed window. There it equals $j-\sqrt{K(c+s)}-sK/(c+s)$, decreasing in $s$ and still positive at $s=0.106$. This proves the exact window if the period is revealed.

Hidden-clock success for a closed interval requires **all three** strict inequalities

$$
l>\alpha,\qquad r<\beta,\qquad l>H(r)=\frac{q/r+c+s}{f/r^2-s}.
$$

The last is precisely the off-diagonal B condition. Its denominator is positive. Since $H$ increases, define $\gamma$ by $H(\gamma)=\alpha$, equivalently

$$
(c+s+s\alpha)\gamma^2+q\gamma-\alpha f=0,\qquad \gamma>0.
$$

We maximize $r/l$ because the actual width in time is $\log(r/l)/5$. Up to $r=\gamma$, the best limiting ratio is $r/\alpha$, increasing. Beyond $\gamma$ the best limiting ratio is

$$
r/H(r)=\frac{f-sr^2}{q+(c+s)r},
$$

strictly decreasing. Thus the unique limiting endpoints in clock coordinates are $\alpha$ and $b=\min(\beta,\gamma)$. They are approached by shrinking the interval about its midpoint in time. The exact answer is

$$
\boxed{T_*=\log(\alpha b)/10,\qquad \rho_*=\log(b/\alpha)/10.}
$$

The endpoint inequalities are strict, so there is no maximizing closed interval. Shorter intervals can slide. In particular, when B limits the width, use the three inequalities to test a shifted design.

## 6. The return of B

The sign of the following expression determines which upper endpoint wins.

$$
R(s)=\alpha\left(\frac{f(c+s)}K-s\right)-q/\beta-c-s .
$$

It is positive precisely when $B(\alpha,\beta)>s$, so $b=\beta$. The derivative is

$$
R'=\alpha'\left(\frac{f(c+s)}K-s\right)+\alpha(f/K-1)-\frac{q\beta}{2K}-1,
\qquad \alpha'=\frac{aL}{(c-s)^2(2\alpha+h)}.
$$

The certificate gives $R'>0.395$ on the whole band and brackets the unique zero at $s=2\epsilon_0$. At this zero A, B and C all touch. A and B use the identical E explanation, $Z=\beta$ and $v=1$. Both have second difference $s$. A’s first difference lies strictly between $-s$ and zero, while B’s is $-s$. Therefore B’s corner is exactly the left endpoint of A’s shared segment.

At $\epsilon=0.0528$ the hidden upper endpoint is approximately 0.14396522636948, below the revealed limit 0.14396778024369. Here is an interior counterexample. **Every** period from 0.143708 to 0.143967 works if revealed. With M period 0.143708 and delay 0.026038, or E period 0.143967 and delay zero, the same record $(0.464612,0.762990)$ fits strictly inside both error boxes. Better amplitude precision widens both clock windows. It also exposes a new way to confuse the two pulses.

## 7. Exactly three fixed affine tests are needed

At $\epsilon=0.053$ take $l=\alpha$ and $r=\beta$ in the three tests of §3. They work for every actual period in the entire **open** window, since $Z$ is strictly interior and B has slack. They use only the two observed numbers. The dial and timestamps can be omitted.

Could two fixed affine sign tests with arbitrary Boolean logic do this? No. The claim concerns simultaneous tests of the two readings with exact real coefficients. The tests must work across the entire open window.

1. Both classes approach every point of A’s horizontal contact segment as the upper period is approached from within. A decision based on finitely many lines is locally constant away from those lines. They must cover this whole segment, so one line must be its horizontal supporting line.
2. The two classes also approach C’s contact point, which lies strictly below that line. At C the second E reading has the largest delay and the shorter period. At A it has zero delay and the longer period. Both contacts add the same positive error to E’s second reading. The remaining line must pass through C. In a small disk about C disjoint from the horizontal line, vary the M delay slightly on each side of the C delay at the limiting low period. The M corner with errors $(+\epsilon,-\epsilon)$ traces a straight segment of slope $h/\alpha$, by the first-piece and middle-piece formulas. If the remaining line crossed this segment transversely, M would occur on both open sides even for periods just inside the window, by continuity. Both sides would then report M. But E records with errors slightly inside their box approach C through a set with interior, so some must lie off the line. Therefore the other line must be exactly $D_C$.
3. At the common interior period 0.143886, take M delay 0.03 with errors $(+\epsilon,-\epsilon)$, or E delay zero with errors $(-\epsilon,+\epsilon)$. These two records lie strictly below both forced lines. Their correct labels differ. The third comparison $D_B$ separates them.

Thus B can be absent from the limiting ambiguities while a third comparison is still essential. Here $D_B$ supplies it. This is a statement about a class of decoders. It does not establish a physical gate count or coefficient precision.

## Check the arithmetic

Run `python3 -I -S check_hidden_clock.py` with Python 3.9 or later. The checker uses exact fractions. It evaluates $e^{5t}$ by reducing the exponent by 16, summing through degree 39, bounding the remaining tail by the first omitted term divided by $1-(5t/16)/41$, then squaring four times with outward rounding. Square roots use integer square roots on a rational grid. Decimal time brackets are checked by exponentiating their endpoints. This certifies the finite inequalities used above. The logical argument is written here and has not been checked by a proof assistant.
