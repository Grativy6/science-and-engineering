# Between Ticks · Five bits of working memory

[Play with the 210 conflicts](Between-Ticks.html) · [C decoder](reachable.h) · [Rational checks](check_reachable.py) · [Test records](MAP.md)

**Exactly 21 states are necessary and sufficient. Five bits hold them.** This is the minimum for deterministic, zero-error classification after observing only the two Split Ticks codes in sequence. The input widths remain 22 then 23. Only the information retained from the first reading changes.

The [previous 20-bit count](../split-ticks/split-ticks.md#a-smaller-register-between-ticks) requires preserving the old classifier’s answer on *every* unsigned code pair. Chris asked what happens if we only care about records that can actually occur. An unobserved region between the possible M and E readings can contain many equivalent decision cutoffs. We can choose the same cutoff for an entire range of first codes.

## A one-code example

Two admissible histories produce these records. Their full inputs and 209 further examples are in [the witness table](conflicts.csv).

| Pulse | First code I | State | Second code J | Decision |
| --- | ---: | ---: | ---: | --- |
| Middle-heavy M | 1153925 | 0 | 5432409 | M |
| Ends-heavy E | 1153926 | 1 | 5432409 | E |

If the first code has been discarded and these two histories leave the same state, the second observation presents the same input to the same decoder. At least one answer must then be wrong. This argument makes no assumption about what the decoder does with impossible records.

## What counts as memory?

The first code I enters the encoder once. It leaves a state $s(I)$, and the raw code disappears. The next step receives only $s(I)$ and J. All input-dependent flags, branches, saved values and side channels would count toward the state. We assume no timestamp, measured delay, earlier pulse history or extra sensor information. The program and immutable constants do not depend on the observed record.

| Requirement | States | Minimum binary width |
| --- | ---: | ---: |
| Preserve the old decision for every code pair | 793,433 | 20 bits |
| Correctly classify every pair reachable in this model | 21 | 5 bits |

The cost reduction is in live state. The [reference C code](reachable.h) spends 40 fixed 32-bit words (160 bytes on the tested compiler) for cut points. It uses a byte as the carrier for a five-bit value. A comparator implementation could hardwire the constants. No silicon area, total memory saving, energy saving or clock speed is inferred.

## The decoder

Find the row containing I. Keep its row number. On receiving J, answer M exactly when J is at least the listed cutoff. Otherwise answer E.

| State | Inclusive first codes | Cutoff for J |
| ---: | ---: | ---: |
| 0 | 0–1153925 | 0 |
| 1 | 1153926–1153926 | 5432410 |
| 2 | 1153927–1153928 | 5432412 |
| 3 | 1153929–1153932 | 5432416 |
| 4 | 1153933–1153939 | 5432423 |
| 5 | 1153940–1153952 | 5432435 |
| 6 | 1153953–1153975 | 5432457 |
| 7 | 1153976–1154034 | 5432497 |
| 8 | 1154035–1154251 | 5432599 |
| 9 | 1154252–1155046 | 5432974 |
| 10 | 1155047–1157963 | 5434348 |
| 11 | 1157964–1168664 | 5439390 |
| 12 | 1168665–1207917 | 5457885 |
| 13 | 1207918–1351910 | 5525730 |
| 14 | 1351911–1715476 | 5774608 |
| 15 | 1715477–1882427 | 6173548 |
| 16 | 1882428–1929320 | 6336170 |
| 17 | 1929321–1942492 | 6381847 |
| 18 | 1942493–1946191 | 6394677 |
| 19 | 1946192–1947230 | 6398280 |
| 20 | 1947231–4194303 | 6398901 |

State 0 can accept every J because no E can have so low a first code. States 21–31 are unused. The C implementation rejects those values and out-of-width inputs. A record inside the width but outside the model can receive an arbitrary answer. This classifier does not certify signal validity.

## Continuous model

Take [Split Ticks](../split-ticks/split-ticks.md#model) unchanged. The two four-slice inputs have rates (0.8, 1.2, 1.2, 0.8) and (1.2, 0.8, 0.8, 1.2), each slice lasting 0.0875 intervals. The first-order response starts at zero with time constant 0.2. A history has hidden period $P\in[0.1438844,0.1438886]$ and hidden delay $\delta\in[0,0.08]$, constant across its readings at $P,2P$. Different explanations may use different timings. Independent errors of at most $e=0.053$ are added before nearest rounding, ties to even, on grids with scales $N=2^{22}$ and $Q=2^{23}$. No clipping.

Use the same constants $a=\exp(7/16), L=\exp(2/5), c=2/5, p=c(2+a), q=c(3-a), j=ca^3, f=q+j$. Write $l,r$ for the exponential clock coordinates of the two period endpoints. For a single history introduce

$$
X=\exp(5P),\quad u=\exp(5\delta),\quad t=u/X,\quad z=t/X.
$$

Thus $l\le X\le r$ and $1\le u\le L$. The response pieces from [Hidden Clock](../hidden-clock/engineering.md#model) reduce on this domain to

$$
M_1(t)=\max(2c(1-t),3c-pt),\qquad E_1(t)=\min(3c(1-t),2c-qt),
$$
$$
M_2(z)=\min(3c-pz,2c+(j-p)z),\qquad E_2(z)=\max(2c-qz,3c-fz).
$$

The same $t$ governs both ticks. Define the inverse first-reading functions

$$
U(v)=\max(1-v/(2c),(3c-v)/p),\qquad V(v)=\min(1-v/(3c),(2c-v)/q).
$$

These inverses follow by solving the two affine pieces. Both first readings decrease strictly with $t$. The checker verifies the piece domains and that even noisy rounded codes are in range.

## Why each row works

For a proposed row $[a_0,b_0]$ with cutoff K, set

$$
v_-=(a_0-1/2)/N-e,\qquad v_+=(b_0+1/2)/N+e.
$$

Every M in this row needs $M_1\ge v_-$. Hence $t\le u_*=\min(L/l,U(v_-))$, so $1/r^2\le z\le u_*/l$. A lower bound on its noisy, scaled second reading is

$$
D_M=Q\big(\min(3c-pu_*/l,2c+(j-p)/r^2)-e\big).
$$

For E, if $E_1(L/l)>v_+$ then that shape is impossible in the row. Otherwise $E_1\le v_+$ gives $t\ge v_*=\max(1/r,V(v_+))$. Because $z=t/X=t^2/u$, it is at least $z_*=\max(v_*/r,v_*^2/L)$. The upper bound for E is

$$
D_E=Q\big(E_2(z_*)+e\big).
$$

The [checker](check_reachable.py) proves $D_M>K-1/2$ and, wherever E is possible, $D_E<K-1/2$ for every row. All comparisons are strict. They cover both ties and the interiors of the first-code cells. There is no need to iterate the $2^{45}$ raw pairs.

**How the table was found.** Start with the M-only prefix. From the next first code use the lower M bound to choose a high admissible cutoff. Extend the row until the upper E bound would reach the rounding boundary. Repeat. This is a way to find a candidate. The two proofs here do not assume this search is optimal.

## Why even an arbitrary decoder needs 21 states

Select I = 1153925 for the first row, then the first code of each other row. We show that every two of these 21 representatives must be kept distinct. Take any earlier representative $i$ and later representative $k$.

**An E record for k.** Put $\eta=1/10000$ and choose the ideal first value $(k+1/2-\eta)/N+e$. Its ratio is $t=V((k+1/2-\eta)/N+e)$. Take $X=\min(r,L/t)$ and $u=tX$. The checker verifies $1/r<t<L/l$, so both clock and delay are legal. Apply errors $(-e,+e)$. The first code is k and the second rounds inside a unique cell $J_k$.

**An M record for i with that same second code.** Hold $X=l$. Move the ideal first reading linearly from $(i-1/2+\eta)/N-e$ to $i/N$. At each instant choose $t=U(M_1)$ and $u=lt$. The endpoint delays are legal and the inverse is monotone, so all intermediate delays are legal too. Move the first error linearly from $+e$ to 0 and the second from $-e$ to $+e$. The noisy first reading stays in the interior of cell i. The noisy second value changes continuously, including at a rate change.

For each of the 210 pairs the checker verifies the starting scaled second value lies below $J_k+1/2$, the ending value above $J_k-1/2$, and the start below the end. The path therefore reaches the interior of cell $J_k$. These two histories require opposite decisions at the same second code. Reusing even one state among the 21 representatives would make that impossible. Four bits have only 16 values.

**Separate replay.** A [second implementation](witnesses.py) constructs explicit periods, delays and error pairs. It uses floating point only to propose decimal inputs. Each proposal is then checked from the original piecewise relaxation equation with rational interval bounds. All 420 histories are strictly inside their claimed rounding cells. This supplies a direct verification of the lower bound without needing the interpolation step.

## Limits

The result is exact for this synthetic, deterministic, two-label task. It makes no promise about a converter whose period, gain, offsets or jitter exceed the model. Detecting invalid records, changing either precision or preserving a confidence score would define a different memory problem.

[Replay commands and evidence](MAP.md#checks) · [All experiments](../README.md)

[The table-free challenge](README.md#the-table-free-challenge)
