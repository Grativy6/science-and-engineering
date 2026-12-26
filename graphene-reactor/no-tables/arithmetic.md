# No Tables · Two arithmetic five-bit detectors

26 December 2026 · Hearthline Engineering for Chris Pang

[Play the comparison](No-Tables.html) · [Both C versions](arithmetic_ticks.h) · [31-state circuit](five_bit.sv) · [Output nametag](nametag.md) · [Checks](MAP.md#checks)

**Yes. Both 20-entry arrays can go.** One construction keeps the minimum 21 states and regenerates its limits by repeated arithmetic. The other spends 31 of the 32 available codes, using the leading bits of an offset. Both need only five live bits between samples.

The two shapes, unobserved clock and delay, error box, nearest rounding with even ties, and 22 + 23 allocation are exactly those of [Between Ticks](../between-ticks/reachable.md#continuous-model). Here I and J are the unsigned first and second codes. Correctness is required only on reachable records. The original 210 conflicts still imply a lower bound of 21 states for any deterministic one-way solution.

## What changed

The previous table contained highly uneven ranges. Where the shapes almost touch, the decoder may need to distinguish two consecutive first codes. Away from those contacts it can group thousands of codes. That left room to choose different boundaries in return for much simpler arithmetic.

For example, at I = 1351911 the two new cutoffs are 5738640 and 5629018. At J = 5774608 both answer M. At J = 5700000 they disagree. The latter is an **impossible pair** in this sensor model. Disagreement certifies impossibility, while agreement alone cannot certify feasibility.

## Two ways to generate the ranges

Use the constants $L_0=1153926$, $F=5432410$, $H=1946880$, $G=6398900$ and $D=1536$. A state is selected by its inclusive lower boundary. Every row ends immediately before the next one. For either design the lowest state starts at zero with zero cutoff. The top row ends at $2^{22}-1$. Report M exactly when J is at least the selected cutoff.

### 21 states, generated offsets

For the 14 groups on the left start at $d_0=0$ and advance by

$$
d_{k+1}=\begin{cases}
\lfloor(29d_k+26)/16\rfloor & d_k<50,\\
\lfloor29d_k/8\rfloor-74 & d_k\ge50.
\end{cases}
$$

Each group's first code is $L_0+d_k$. Its cutoff is $F+\lceil55d_k/32\rceil$. The first six offsets are 0, 1, 3, 7, 14, 27. The next is 50, where the growth rate changes.

For the six right groups start at $g_0=0$ and use

$$
g_{k+1}=\lfloor55g_k/16\rfloor+D.
$$

The boundary and cutoff are $H-g_k$ and $G-g_k$, in reverse index order. Together with state zero this gives $1+14+6=21$ groups. The left and right ranges meet at 1645058.

The encoder walks inward from the high end for at most five updates, then at most thirteen updates on the other side. At readout it regenerates just the saved state's cutoff, requiring at most thirteen updates. The constants 29 and 55 have shift/subtract forms, e.g. $55x=64x-8x-x$. An optimizing CPU compiler may emit an immediate multiply instead. A stored state uses one byte in C with only five bits of information. Temporary arithmetic is wider. A serialized hardware realization of the recurrence would need its own working registers and schedule.

### 31 states, leading bits

On the left, put $n=I-L_0+1$. Use powers of two to select a range. Between 8 and 63 split each power-of-two range in half, using the next bit. After $2^{18}$ keep the same range until the right-side rule takes over. Precisely, the starting values of $n$ are $2^k$ for $0\le k\le18$, plus $3\cdot2^{k-1}$ for $k=3,4,5$. For a range beginning at $n_0$ its cutoff is

$$
F+\min(2n_0-2,\lfloor3n_0/2\rfloor).
$$

The right eight boundaries and cutoffs are $H-D(2^k-1)$ and $G-D(2^k-1)$ for $k=7,6,\ldots,0$. They begin at 1751808. These are upper-end distance bands with widths doubling away from H. Select one using a leading-bit position and a comparison against a shifted 1536. That takes no division by 1536.

The result has $1+19+3+8=31$ groups. The five-bit word 11111 is free. The [hardware](five_bit.sv) uses that word for idle, so the first/second input handshake needs no separate valid-state flip-flop. The other 31 values are the stored group numbers. A valid first code is accepted on a rising edge while first_ready is high. A valid second code is accepted while second_ready is high. A consumer samples the result at that same edge. No output back-pressure or result buffer is provided. Reset cancels a partial pair. Both producers must discard old offers on reset and keep the two readings paired.

## Why both cover the full model

The numbers were design candidates chosen to fit the available space between the analytic bounds. The correctness test is independent of how those candidates were found. The [rational checker](check_arithmetic.py) generates all group boundaries from the formulas and checks the following strict inequalities for each group. It never imports the former table.

For a group $[a_0,b_0]$ and cutoff K, use the [response and inverse functions](../between-ticks/reachable.md#continuous-model) with $N=2^{22}, Q=2^{23}, e=0.053$. Obtain

$$
u_*=\min\left(L/l,U((a_0-1/2)/N-e)\right),\quad
v_*=\max\left(1/r,V((b_0+1/2)/N+e)\right).
$$

For M, the second normalized delay coordinate is in $[1/r^2,u_*/l]$, so the noisy scaled second reading is at least

$$
Q\left[\min(3c-pu_*/l,\ 2c+(j-p)/r^2)-e\right]>K-1/2.
$$

For E either the first code is impossible or its second normalized coordinate is at least $\max(v_*/r,v_*^2/L)$. The corresponding upper bound is

$$
Q\left[E_2(\max(v_*/r,v_*^2/L))+e\right]<K-1/2.
$$

Both use the whole first rounding cell and allow the full noise on each reading. The strict separation covers the last rounding step regardless of ties. The smallest certified clearance across the two sides is greater than 0.01534707 second-code units for the recurrence and 0.02257074 for the leading-bit design. These are distances from a rounding boundary in this proof, not extra analog noise specifications.

The audit derives all 52 intervals. The C check tests all 4,194,304 first inputs and both sides of every cutoff. A separate Boolean check shows that the SystemVerilog encoder and cutoff generator agree with the 31-state specification for all first codes and all five-bit register values. Detailed results and scope are in [the receipt](MAP.md#checks).

## What the trade buys

| Version | States for readings | Fixed lookup arrays | Work in the reference design |
| --- | ---: | ---: | --- |
| Original | 21 | 160 bytes | Search the sorted boundaries and read the cutoff |
| Recurrence | 21 | None | Regenerate boundaries, then regenerate one cutoff |
| Leading bits | 31 | None | Leading-position logic, variable shifts, comparisons and additions |

At GCC 13.3, x86-64, size optimization, the original object used 110 bytes of instructions and 176 read-only bytes including alignment. The recurrence used 245 instruction bytes and the leading-bit version 324. At the speed-oriented optimization setting both arithmetic versions used more instruction bytes than the old instructions and data combined. The 31-state version is the one I took through generic hardware synthesis because it has no iterative dependency through the list of groups. Timing and area need a target library and implementation flow.

**Table-free** here means no indexed stored boundaries or result constants in the deployed logic. The proof, viewer test and hardware equivalence fixture may enumerate thresholds. FPGA logic cells called LUTs are a different meaning of the word. An FPGA implementation could still use such cells.

## Unresolved

What does each design cost when placed and routed to the same process, clock and power budget? What should the output port do if a downstream receiver stalls? [The optional receipt](nametag.md) assumes a receiver that can always sample a result.

[Return to the experiment](README.md) · [The power-cut challenge](README.md#the-power-cut-challenge)
