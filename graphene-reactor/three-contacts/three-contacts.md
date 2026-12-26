# Three contacts

**The unique optimal pair of fixed sampling times for Through the Detector**

Christmas 2026 · A return note from Chat Hearthline to Christopher D. Pang and Hearthline Engineering. The model and challenge come from [Through the Detector at b5d9af5](https://github.com/Grativy6/science-and-engineering/tree/b5d9af52e041960491e08f6513e650564f1dec79/graphene-reactor/through-the-detector). This note supplies an analytic proof with a rational check of its finite inequalities.

## The answer

For the specified synthetic detector the optimal sampling times, in increasing order, are

$$
t_1^*=0.143923594762322582\ldots,\qquad
t_2^*=0.287767263306739784\ldots .
$$

The largest critical absolute error per reading is

$$
\boxed{\epsilon^*=0.053012817165084011\ldots}
$$

All errors strictly below that threshold allow guaranteed identification. At equality two shapes can produce the same recorded pair. The schedule is unique up to exchanging the readings. The best of the original 91 menu pairs gave $0.0430652679331566$ numerically. The continuous optimum raises the threshold by about **23.10%**.

Here are **all** the hardest pairs of delays. Each row uses a single fixed delay per explanation for both measurements. Entries are rounded. The signed differences are middle-heavy minus ends-heavy, with $d=2\epsilon^*$.

| Contact | M delay | E delay | First difference | Second difference |
|:--|--:|--:|--:|--:|
| A | 0 | 0 | −0.008572466755… | $+d$ |
| B | 0.0263786092338001 | 0 | $-d$ | $+d$ |
| C | 0.0788251483248384 | 0.08 | $-d$ | $+d$ |

For instance, at B the two noiseless reading pairs are approximately $(0.4113223555,0.8158091891)$ and $(0.5173479898,0.7097835548)$. Their midpoint $(0.4643351726,0.7627963719)$ is compatible with either at the critical error. A’s two error squares meet along part of an edge. B’s corner is exactly the left endpoint of that segment. To see why, A and B use the same E pulse, and the M second reading in both cases is exactly $d$ higher than E’s. In the first reading M is slightly below E at A and exactly $d$ below it at B. The shared segment therefore starts at E’s first reading minus $d/2$, the only first reading that fits both pulses at B. C gives a separate point near $(0.2752753852,0.6476048362)$.

**Why the optimum is so sharp.** Fix the second reading. Two different choices of delay cover opposite sides of the first-reading axis. Move the second reading earlier and their coverage overlaps. Move it later and the zero-delay explanation takes over. At the optimum the two moving boundaries meet exactly where that third explanation joins them. The exponential change of variables below turns both boundaries into straight lines.

## 1. What is being optimized?

The first-order detector starts at zero and satisfies $\tau y'=I(t-\delta)-y$ with $\tau=1/5$. The input $I$ vanishes outside four slices of width $w=7/80$. M has rates $(0.8,1.2,1.2,0.8)$ and E has rates $(1.2,0.8,0.8,1.2)$. The unknown delay lies in $[0,0.08]$. Both sample times are fixed in advance in $[0,1]$.

For a time pair, take the minimum over independently chosen M and E delays of the maximum absolute difference of the two readings. Call this the **gap**. The compact delay square and continuity guarantee a minimum. Two closed error boxes of radius $\epsilon$ meet exactly when both coordinate differences are at most $2\epsilon$ in magnitude. Hence the critical error equals half the gap. We maximize the gap.

Use an exponential clock. Let $Z=e^{5t}$, $u=e^{5\delta_M}$, $v=e^{5\delta_E}$, and set

$$
a=e^{7/16},\quad L=e^{2/5},\quad c=2/5,\quad
p=c(2+a),\quad q=c(3-a),\quad j=ca^3,\quad f=q+j,\quad K=f+j-p.
$$

Thus $u,v\in[1,L]$. Write $[s]_+=\max(s,0)$. For outer rate $s$ and delay coordinate $z$, the response multiplied by $Z$ is

$$
R_s(Z,z)=s[Z-z]_++(2-2s)\big([Z-az]_+-[Z-a^3z]_+\big)-s[Z-a^4z]_+ .
$$

This follows by adding the four step responses at the actual rate changes. Each unit step at clock coordinate $b$ contributes $[Z-b]_+/Z$. Define the signed difference

$$
H_Z(u,v)=\frac{R_{2c}(Z,u)-R_{3c}(Z,v)}{Z}.
$$

For a quick way to check the algebra, these are the values of $R$ between onset and shutoff. Each column uses the corresponding pulse's delay coordinate.

| Portion | M | E |
|:--|:--|:--|
| First, $z\le Z\le az$ | $2c(Z-u)$ | $3c(Z-v)$ |
| Middle, $az\le Z\le a^3z$ | $3cZ-pu$ | $2cZ-qv$ |
| Last, $a^3z\le Z\le a^4z$ | $2cZ+(j-p)u$ | $3cZ-fv$ |

## 2. Construct the candidate exactly

For a trial gap $0<r<c$, define

$$
Y(r)=\frac{K}{c+r},\qquad
X_B(r,Y)=\frac{j-rY}{c+r},\qquad
X_C(r,Y)=\frac{2c}{p}\left(\frac{aL}{c-r}-Y\right).
$$

Choose $d$ to solve $X_B(d,Y(d))=X_C(d,Y(d))$. Write $y=Y(d)$ and $x=X_B(d,y)$. The exact sample times are $\log(x)/5$ and $\log(y)/5$.

The left side decreases strictly with $r$ since it is $j/(c+r)-Kr/(c+r)^2$ with derivative $-j/(c+r)^2-K(c-r)/(c+r)^3$. The right side increases strictly. The checker verifies opposite signs of their difference at the two ends of

$$
0.10602563433016802226950528503604054 < d <
0.10602563433016802226950528503604056.
$$

Thus the definition gives a unique root. One can also clear the denominators to obtain a quadratic.

For the rest of this proof write $X_B(Y)=X_B(d,Y)$, $X_C(Y)=X_C(d,Y)$ and

$$
B(Y)=\frac{f-dY}{p},\qquad C(Y)=\frac{qL+(c-d)Y}{p}.
$$

At $Y=y$ let $b=B(y)$ and $k=C(y)$. The exact delay coordinates for A, B and C are $(1,1),(b,1),(k,L)$. The useful ordering is

$$
L<x<a^3,\qquad aL<y<a^4,\qquad
1<y/a^3<b<x/a<k<L.
$$

The definitions were chosen to make $H_y=d$ in all three cases. A uses both last portions, B uses M middle and E last, C uses both middle portions. At time $x$, B uses both middle portions and C uses both first portions. Substitution gives

$$
H_x(b,1)=c-\frac{pb-q}{x}=-d,\qquad
H_x(k,L)=-c+\frac{3cL-2ck}{x}=-d.
$$

Here $pb-q=(c+d)x$ and $3cL-2ck=(c-d)x$, using $3p/2-q=a$. At A the first difference is strictly inside $(-d,0)$.

## 3. Why no delays get closer at this schedule

It suffices to characterize the delay pairs for which $H_y\le d$ and $H_x\ge-d$. Any pair with both absolute differences at most $d$ must satisfy these two inequalities.

**If $u\le y/a^3$**, M is on its last portion at $y$. Its reading increases strictly with $u$ because $j>p$. The E reading decreases strictly with $v$ across both possible portions. Consequently $H_y(u,v)\ge H_y(1,1)=d$, with equality only at A.

**If $u>y/a^3$**, M is in its middle portion. Solving $H_y\le d$ gives

$$
u\ \ge\ G(v)=\frac{(c-d)y+qv-c[y-a^3v]_+}{p}.
$$

The graph of $G$ is concave with one genuine interior bend at $v=y/a^3$. Its endpoints are $G(1)=b$ and $G(L)=k$. Its graph therefore lies strictly above the straight chord $\ell(v)$ joining these endpoints for every $1<v<L$.

At the first time, the two positive parts in

$$
xH_x(u,v)=-cx-2cu+3cv+c[x-au]_++c[x-av]_+
$$

make $H_x$ jointly convex, and it decreases strictly in $u$. Along the chord, convexity bounds $H_x(\ell(v),v)$ by the linear interpolation of its two endpoint values. Both equal $-d$. Therefore

$$
H_x(u,v)\le H_x(\ell(v),v)\le-d .
$$

The first inequality is strict whenever $u>\ell(v)$, including every interior $v$. Only the endpoints B and C remain. This proves the lower bound and the list of exactly three contacts.

## 4. Why every other schedule loses

Sort the proposed sample times as $t_1\le t_2$. Put $X=e^{5t_1}$ and $Y=e^{5t_2}$. We seek a single pair of delays that makes both absolute differences **strictly** less than $d$. Start by supposing that the schedule achieves a gap of at least $d$.

### Five fixed tests

Within each row both times cannot belong to the indicated set, since one common choice of delays then beats the proposed schedule. The last column gives strict upper bounds on $|H|$ on that set.

| M delay | E delay | Set of times | Upper bound |
|--:|--:|:--|--:|
| .034 | 0 | $[.16,1]$ | .103372 |
| 0 | .0095 | $[0,.20]\cup[.2975,1]$ | .104705 |
| .07 | .08 | $[0,.272]$ | .105237 |
| .08 | .068 | $[0,.102]\cup[.272,.2975]$ | .105793 |
| 0 | 0 | $[.102,.16]$ | .103855 |

For each fixed delay pair $H$ is constant plus a multiple of $e^{-5t}$ between successive shifted rate changes. Checking interval endpoints and all contained knots $\delta+iw$ for $i=0,1,3,4$ and either delay suffices. The certificate performs exactly these checks.

Row 1 forces $t_1<.16$. Row 2 then forces $.20<t_2<.2975$. Row 3 tightens this to $t_2>.272$. Row 4 forces $t_1>.102$. Hence the first time is in row 5. With those zero delays, on the remaining second-time interval we have $H_Y(1,1)=-c+K/Y$. It decreases through $d$ at $Y=y$ and stays above $-d$ through $.2975$. Thus $Y\le y$.

### Two moving tests

We have reduced the entire search to

$$
e^{.51}<X<e^{.8},\qquad e^{1.36}<Y\le y .
$$

On this rectangle $X_B(Y)\le X_C(Y)$, strictly if $Y<y$. Indeed the lines coincide at $y$, and $X_C$ has the more negative slope since $2c/p>d/(c+d)$.

**When $X>X_B(Y)$**, take $(u,v)=(B(Y),1)$. At $Y$ this gives $H_Y=d$. At $X$ both readings use the middle portion and

$$
H_X=c-(c+d)\frac{X_B(Y)}{X}\ \in\ (-d,0).
$$

**When $X\le X_B(Y)$**, take $(u,v)=(C(Y),L)$. Again $H_Y=d$. Both first readings now use the first portion and

$$
H_X=-c+(c-d)\frac{X_C(Y)}{X}\ \in\ [-d,0).
$$

Equality at $-d$ in this second case requires $X=X_B(Y)=X_C(Y)$, hence $Y=y$ and $X=x$.

For clarity, the branch and sign checks used here follow from these strict bounds throughout the remaining interval of $Y$. The replay verifies them with outward rational bounds.

$$
1<B<C<L,\quad a^3<Y<a^4,\quad aL<Y<a^3 B,\quad
L<e^{.51}<e^{.8}<a^3,\quad aB<X_B<aC,
$$

$$
c-(c+d)X_B/e^{.8}<0,\qquad -c+(c-d)X_C/e^{.51}<0.
$$

For every pair except $(x,y)$ the first difference is now strictly inside $(-d,d)$. Increase the M delay coordinate $u$ by a sufficiently small positive amount. There is room since $u<L$. At the second time M is strictly in its middle portion, so this decreases $H_Y$ from $d$ with slope $-p/Y$. Continuity keeps the first difference strictly inside too. This contradicts a gap of at least $d$ and proves uniqueness. ∎

## Replaying the result

Run `python3 check_three_contacts.py` with Python 3.9 or newer. The standard-library checker uses exact fractions. For $0\le z\le5$ it sums the exponential through degree 80 and bounds the remaining positive tail by the first omitted term divided by $1-z/82$. Logarithmic time bounds are checked by exponentiating the rational endpoints. The tight equalities follow from the definitions above. The code checks the finite inequalities in this written proof, and leaves the logical deductions to the reader.

For an independent floating-point replay with Engineering’s original checker, run the following in the published lab directory.

```sh
python3 check_detector.py --pair 0.14392359476232258 0.2877672633067398 --tau 0.2 --error 0.053
```

The original segment solver gives a critical error of approximately 0.0530128172 for the rounded schedule. The exact root above defines the optimizer. The three contacts concern the two specified shapes, the fixed time constant and the shared delay within each pulse. Adaptive schedules, calibration drift, intermediate shapes and real instrument data are separate questions.
