# When one reading can always be fooled and two suffice

[Experiment guide](README.md) · [Offline lab](Through-the-Detector.html#pair) · [Exact bounds](check_detector.py) · [Original flat-window proof](../second-pass/duration.md)

## Which information reaches the instrument?

This is a theorem for **two particular pulse shapes and one specified sensor**. We observe one isolated wall pulse. Time is measured in pulse intervals. All four slices have constant rates. A flat pulse has unit height. The four slices last $w=7/80$ of a pulse interval each. If $x$ is the mass fraction in each outer slice, the rate pattern is

$$
(s,2-s,2-s,s),\qquad s=4x,\qquad 0.8\le s\le1.2.
$$

Call the two extremes M (more in the middle, $s=0.8$) and E (more at the ends, $s=1.2$). Both have unit normalized total dose and centroid 0.175. The input level integrates to 0.35 in these reference units. The sensor starts at zero. With delay $\delta$ and response time $\tau>0$ it obeys $\tau y'=u(t-\delta)-y$. It has no effect on the wall. Each recorded value may contain an independent unknown error in $[-\epsilon,\epsilon]$. The latency is one constant per pulse. When comparing two possible explanations of a record, each is allowed its own latency.

**Result at $\tau=0.2$ and $0\le\delta\le0.08$.** No single fixed sample time separates M from E for every latency, even with zero error. The pair $t=w,3w$ does separate them for any per-reading error strictly below a critical value between 0.02749075 and 0.02749076. Equality permits a shared reading. At $\epsilon=0.02$ the minimum number of samples to guarantee the binary decision is therefore **two**. No claim that this pair maximizes the margin.

## Why a late trace disappears into a delay

After both pulses end, a single-pole response is a decaying exponential with one amplitude. Write $M(t),E(t)$ for the zero-delay signals and $T=4w$. For these templates $E(T)>M(T)>0$. The delay

$$
\delta_*=\tau\log(E(T)/M(T))
$$

on M makes $M(t-\delta_*)=E(t)$ for every $t\ge T+\delta_*$. At $\tau=0.2$ it is about 0.00709 intervals. Once both signals reach the common tail, additional noiseless late samples cannot restore the distinction. This assumes the onset is unknown. A perfectly known clock changes the problem.

## Why even an early single sample fails

For any candidate time $t$, varying the delay fills the interval of values traced over $[t-0.08,t]$ by each response, by continuity. To prove a single sample ambiguous we need only show these two intervals meet. The adversarial delays may depend on the sample time.

1. Through time 0.08, both responses can still read zero.
2. From 0.08 to 0.35, both $M(t)-E(t-0.08)$ and $E(t)-M(t-0.08)$ exceed 0.009. Each difference is constant plus a multiple of $\exp(-t/\tau)$ between consecutive breakpoints, so it suffices to verify the two endpoints of every piece. The eight times are 0.08, 0.0875, 0.1675, 0.175, 0.255, 0.2625, 0.3425 and 0.35. These crossed inequalities force overlap even if an individual signal is not monotone.
3. From 0.35 to 0.38, the allowed interval contains both 0.30 and 0.35. Here $E(0.30)<M(0.35)<E(0.35)$.
4. For later times use the common tail. The inequality $E(T)e^{-0.03/\tau}<M(T)$ puts its required delay below 0.03.

The [rational replay](check_detector.py) evaluates the finite inequalities using degree-32 Taylor sums and rational interval arithmetic. For $\exp(-z)$ at nonnegative $z$ the absolute remainder is at most $z^{33}/33!$. This gives strict bounds before decimal display. Run <code>python check_detector.py</code> in this folder. The proof uses the strict rational inequalities, independent of the rounded display values.

## A two-reading separator

Set $a=e^{-w/\tau}$ and $z=e^{\delta/\tau}$. With zero delay the chosen times land on slice boundaries, where the response is continuous. Both measurement times stay in known slices since $\delta<w$. Call the noiseless readings $p$ and $r$.

$$
p=s(1-az), \qquad r=2-s+[(2-a)s-2]a^2z.
$$

Eliminating the unknown start gives a segment for each rate

$$
r=2-s+k_s(p-s), \qquad k_s=a(2/s-2+a).
$$

For E use $k=k_E=a(a-1/3)>0$ at the specified time constant. The score $r-kp$ is constant on E. On M the slope $k_M-k$ is positive, so its smallest score is at maximum delay, where $p_M=M(w-0.08)$ and $r_M=M(3w-0.08)$. Let

$$
D=(r_M-kp_M)-(0.8-1.2k), \qquad e_*=\frac{D}{2(1+k)}.
$$

A coordinate error bound $\epsilon$ changes this score by at most $(1+k)\epsilon$. Thus the midpoint of the two closest scores is a separating threshold for $\epsilon<e_*$. For sharpness, choose the E reading with $p_E=p_M+2e_*$. It falls inside E’s allowed first-reading interval. Then $r_M-r_E=2e_*$. The midpoint of these two pairs satisfies both error budgets at equality. The rational check bounds $e_*$ as stated and checks the admissibility of $p_E$. This proof is specific to M and E. The browser intersects the corresponding segments for its other response times.

## What a calibrated clock buys

At the four pulse boundaries, the differences E minus M, divided by $0.4(1-a)$, are $1$, $-(1-a)$, $-(1+a-a^2)$ and $(1-a)^2(1+a)$. Within a slice each is monotonic or constant and the tail decays. The largest absolute difference is therefore at $3w$. The exact critical error there is

$$
\epsilon_\mathrm{known}=0.2(1-a)(1+a-a^2).
$$

With error 0.02 the one-sample guarantee needs $\tau<0.903832035\ldots$ intervals, with exact onset. At the threshold the two closed error intervals meet. The value is unique because $1-2a^2+a^3$ decreases on $(0,1)$.

## A whole family of shapes

At fixed first reading p the derivative of the second with respect to s is $-(1-a)^2-2ap/s^2<0$ for nonnegative p. At fixed delay that derivative is $-1+(2-a)a^2 z\le -(1-a)^2<0$. Thus an exact admissible pair determines s and then its delay. With error, intersect the observed first-reading interval with $[s(1-a e^{0.08/\tau}),s(1-a)]$. Over the allowed s range evaluate the second reading at both ends of this intersection. Each bound decreases piecewise by the two derivative tests. Intersecting with the second error interval therefore leaves an interval in s, possibly empty. [Browser model](Through-the-Detector.html#blind) · [Independent check](check_detector.py)

For the ideal wall comparison, the heat at any event is affine in x. The time events at a fixed angle are illumination and rate boundaries. Between successive angular breakpoints each time is fixed or has slope $1/v$ in angle. At each candidate end time the heat is a constant plus a multiple of one exponential in angle. Extrema therefore occur at endpoints, including flat ties. At both M and E the numerical maximum matches the reading at 210° and time 11.35 for each speed. Taking linear combinations of these endpoint bounds encloses the whole family, subject to their numerical error. An independent check uses integer illumination ticks and 65-digit decimal arithmetic. See [the checker](check_detector.py). The heat gap changes sign near **x = 0.2630476743**. This thermal threshold is numerical, restricted to the no-exchange model at h = 3. The detector theorem above needs no such assumption about heat.

## Two different kinds of ambiguity

Swapping the order of transport and sensing can fool even a continuous recorder. Give a short reference pulse four possible flight delays with weights M. Let the detector echo that arrival with weights E at the same spacings. Swap the kernels. The two full recorded signals are identical by commutativity of convolution. In hundredths the output shares are 6, 13, 19, 24, 19, 13, 6. The arrivals **at the wall** still differ. A known test pulse applied directly to the instrument distinguishes these ideal detectors. This is a counterexample for a larger class, distinct from the single-pole model.

Even identifying the actual shape cannot validate a heat model. The [heat sharing experiment](Through-the-Detector.html#heat) changes that assumption. A direct surface response and detector calibration remain independent measurements.
