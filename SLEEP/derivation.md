# When does reconfiguration pay?

## Assumptions

Each environment lasts $h>0$ and favors a different one of two shapes. The environment alternates with perfect symmetry. A whole cycle lasts $2h$. We compare two equal initial amounts and follow intact material without input. The fixed population cannot switch. The responsive population attempts to switch at rate $k\geq0$ only while mismatched. A fraction $c\in[0,1]$ of attempts destroys the unit. Successful attempts move the unit to the matched state. There is no automatic cost at a change of environment.

The shared baseline loss rate is $d_0\geq0$. Mismatched units incur an extra loss rate $\Delta\geq0$. This time-dependent, two-state model instantiates a possible mechanism for the hazard comparison in SLEEP v0.2 Eq. (4). It does not assume a value of the total transition hazard in that equation.

## Propagation

Write $M$ for matched amount and $U$ for mismatched amount. During one phase,

$$
\dot M=-d_0 M+(1-c)k U,\qquad \dot U=-(d_0+\Delta+k)U .
$$

So $\dot N=-d_0 N-(\Delta+ck)U$ with $N=M+U$. Switching redistributes intact material. Only failed attempts add loss beyond the two environmental hazards.

For any full-cycle endpoint $T=2nh$, the fixed population retains $S_F=\exp[-(d_0+\Delta/2)T]$ regardless of its initial mix. For the switching population let $u(t)=U(t)/N(t)$. The exact finite comparison is

$$
\log\frac{S_R}{S_F}=\frac{\Delta T}{2}-
\int_0^T(\Delta+ck)u(t)\,dt .
$$

In the notation of the paper the integral supplies $H_{\rm tr}$. It includes both time spent exposed while waiting and losses incurred in attempts. This also gives a direct interpretation of the boundary. Switching pays if the average mismatched fraction is less than $\Delta/[2(\Delta+ck)]$ when the denominator is positive. Under the defaults this critical fraction is exactly one third.

Put $z=k+\Delta$, $a=k(1-c)/z$, $E=\exp(-d_0h)$ and $F=E\exp(-zh)$. If $z=0$ both strategies tie, so take $z>0$. Integrate the two scalar equations and swap labels as the environment changes.

$$
\begin{pmatrix}M'\\U'\end{pmatrix}
=B\begin{pmatrix}M\\U\end{pmatrix},\qquad
B=\begin{pmatrix}0&F\\ E&a(E-F)\end{pmatrix}.
$$

## Long-run boundary

Write $x=zh/2$, $y=\operatorname{asinh}(a\sinh x)$. The trace and determinant of $B/\sqrt{EF}$ are $2\sinh y$ and $-1$, giving eigenvalues $e^y$ and $-e^{-y}$. The long-run log survival ratio per time is

$$
G(h)=\lim_{n\to\infty}\frac{\log(S_R/S_F)}{2nh}
=\frac{\operatorname{asinh}(a\sinh(zh/2))}{h}-\frac{k}{2}.
$$

For $k>0$, solving $G=0$ gives

$$
c_*(h)=1-\frac{k+\Delta}{k}
\frac{\sinh(kh/2)}{\sinh((k+\Delta)h/2)}.
$$

At a fixed phase length switching wins when $c<c_*$ and loses when $c>c_*$. With $0<c<1$ and $k,\Delta>0$, there is exactly one positive break-even phase length. In fact $f(x)=\operatorname{asinh}(a\sinh x)$ has $f(0)=0$ and

$$
f''(x)=\frac{a(1-a^2)\sinh x}{(1+a^2\sinh^2 x)^{3/2}}>0\qquad (x>0).
$$

Thus $f(x)/x$ increases strictly, so $G$ rises from $-kc/2$ as $h\to0^+$ toward $\Delta/2$ as $h\to\infty$. Those limits establish the crossing. If $c=0$ and both $k,\Delta$ are positive, every positive duration favors switching. If $\Delta=0$ and $k>0$, a positive switching cost always hurts. If $k=0$ both strategies tie. When $c=1$ the result is $G=-k/2$ for all positive $h$.

The common background loss cancels. In dimensionless variables $v=kh$ and $r=\Delta/k$, the ceiling is $1-(1+r)\sinh(v/2)/\sinh((1+r)v/2)$. Multiplying all rates by a common positive factor divides the critical duration by the same factor. The threshold has no assigned value in seconds.

## A fresh start can reverse the verdict once

For a normalized 50/50 initial population define $q_m=(1,1)(B/\sqrt{EF})^m(1/2,1/2)^\top$ after $m$ phases. The eigenvalues above and the starting totals $q_0=1$ and $q_1=\cosh x+\sinh y$ yield

$$
q_m=(1+D)e^{my}-D(-e^{-y})^m,\qquad
D=\tfrac12\left(\frac{\cosh x}{\cosh y}-1\right)\geq0.
$$

Consequently for $n$ full cycles,

$$
\log\frac{S_R}{S_F}=2nhG+\log[1+D(1-e^{-4ny})].
$$

The second term $C(n)$ starts at zero, increases weakly, is concave and has a finite upper bound. For $D,y>0$ its second derivative is $-16y^2D(1+D)e^{-4ny}/[1+D(1-e^{-4ny})]^2<0$. Thus $C(n)/n$ decreases. The log survival advantage per unit time approaches $G$ from above. For this 50/50 start and fixed timing the switching population can go from winning to losing at most once at whole-cycle endpoints. A fixed lead cannot become a switching lead later. These conclusions do not transfer automatically to other starting mixes, changing timing, or asymmetric environments.

For $k>0$ and $c<1$, the positive eigenvector of $B$ gives a periodically settled matched fraction $1/(1+e^{x+y})$ at phase entry. Starting at this composition removes $C(n)$. If $k=0$ there is no attracting composition and the notebook keeps the 50/50 start.

At a given finite horizon increasing the attempt loss cannot improve survival from the same initial mix. Every surviving trajectory with $j$ attempted switches contributes a factor $(1-c)^j$ relative to its cost-free weight. The notebook therefore uses bisection in $c$ to find the fresh-sample ceiling. At a settled start, each rate setting uses its own settled composition and the long-run formula applies at every complete cycle.

## Limits of the calculation

The loss per attempt, one-way adjustment within a phase and abrupt equal-duration forcing are modeling choices. The heading “cost” refers to loss of intact material. This calculation says nothing about energetic expenditure or recovered function. The same apparent behavior could fail to occur for an actual molecule. Independent experimental measurements would be needed to assign the rates and test this mechanism.
