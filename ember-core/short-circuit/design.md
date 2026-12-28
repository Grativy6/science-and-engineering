# Why the same number of ticks takes less time

[Viewer](Short-Circuit.html) · [Summary](README.md) · [All reports](reports.md)

A rising edge launches some calculations that have to reach a register by the falling edge. At 24 MHz they have 20.833 ns. The original compact path needed 41.113 ns. After five trials, the best compact build needs 20.934 ns. A tenth of a nanosecond still matters.

## Keep the clock comparison fair

We kept the full [original timing experiment](../against-the-clock/design.md) for both two-edge readers. Each new design went through the same Yosys and ABC mapping, fanout repair, reset and hold buffering, and [OpenSTA](https://github.com/The-OpenROAD-Project/OpenSTA) checks. The [Nangate45 research platform](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/master/flow/platforms/nangate45/README.md) supplied one typical corner at 1.10 V and 25 °C. The clock is ideal with equal high and low time, 20 ps transitions and 50 ps uncertainty on setup and hold. The guide maps to logic. Every external port retains its prior constraints. There are no new false paths, multicycle exceptions, state banks or extra private steps.

For each ordered pair of edges, let g be the available fraction of a period, either ½ or 1. With reported slack s and primary period P, a path needs gP − s. Take the maximum of P − s/g over all four pairs. This is the setup limit under the assumptions. Multiplying that period by 951 or 943 gives the first reply time because the first rise is tick one. We also tested periods 1% shorter and longer. All ten new builds failed setup on the faster side and passed on the slower side, with positive minimum slack on both sides. The time reported in the table includes setup and uncertainty.

| Change | Compact MHz | Compact cells | General MHz | General cells |
| --- | ---: | ---: | ---: | ---: |
| Original | 12.162 | 592,295 | 12.424 | 301,630 |
| Reciprocal pilot only | 12.232 | 1,011,670 | 12.289 | 680,250 |
| Range bounds | 20.799 | 470,387 | 20.835 | 245,711 |
| Add reply logic | 23.459 | 453,862 | 23.497 | 228,961 |
| Add single-width replay and smaller mass units | 23.809 | 453,807 | **24.282** | 229,540 |
| Add rank offsets | **23.885** | 445,805 | 24.141 | 222,243 |

Only the pilot changes the global mapper. All other changes accumulate from the original reader. Cell counts include the added buffers. They count instances, so they cannot establish chip area or power.

## What shortened the paths

1. **Reciprocal control.** For an unsigned N-bit magnitude x and fixed positive divisor d, take P = N + ceil(log₂ d) and M = ceil(2ᴾ/d). Then 0 ≤ xM/2ᴾ − x/d < 1/d. The quotient cannot cross the next integer and the remainder is x − d floor(x/d). Signed ports restore the signs after division. The [pilot](arithmetic.v) uses [Yosys constant port masks](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_passes_techmap.html). It saved compact very little time and slowed general.
2. **Range bounds.** Four serial public jumps previously used two remainder operations at each endpoint. If r = s mod k, then the next wait is zero for r = 0 and k − r otherwise. Each wait is bounded by eight including the sentinel. The cursor starts below 262, then four waits and a width of at most six still fit nine bits. A self-sized unsigned division keeps surrounding signed integer expressions from widening the operation. The implementation also bounds the group, mass and window calculations. That brought both limiting paths into the reply gate.
3. **Reply and owner logic.** Tray heights use 0 ≤ n ≤ 510 and positive capacity ≤ 518. The signed guard still handles nonpositive capacities. A numerator of at most 1,027 needs eleven bits. The bill numerator is at most 129,774 and fits seventeen bits. The residue numerator ranges from 1 to 131,327, so it needs eighteen. Direct groups have at most eight capacity choices and maximum position 255. Ordinals from 2,048 upward would be outside the group and are rejected before any narrowing. Negative signed values are also rejected. The six ternary crate digits use separate fixed powers of three on the same index. The original permission, refusal and final veto conditions stay in place.
4. **Single width.** After the width search, a spare packet's length equals its height h. A selected index satisfies 0 ≤ index < h, so the quotient is zero and the remainder is the index. Height zero selects nothing. General still divides on aligned groups. The full enumeration probe retains its ordinary multi-width interface. In the mass calculation every coefficient shares a factor of ten. We compute G = 15y + 4 ceil(y/k) directly from the original phase. Taking a ceiling with 15i + 4 then flooring (G − 4t)/15 preserves both original integer divisions. At y ≤ 511 the largest numerator is below 2¹⁴. A shift of 21 with an upward rounded multiplier suffices for the fixed divisors 15 through 109 by the same error bound as the pilot.
5. **Rank offsets.** A shape index selects one interval of positive lengths in order. Subtract the lengths unconditionally, and use a *signed* residual in [0, length) to decide membership. Once negative it stays negative. No comparison needs a previous selection bit. With widths one through six the largest interval has 270 positions and the raw subset rank fits six bits. The [rank replay](replays.json) compares all 98,304 width, format and index combinations, including unselected indices. The smaller circuit wins on compact. General loses about 0.6% with estimated wires, even though it has fewer cells.

## Clock boundary

Signed setup slack from separate full timing runs in picoseconds. A negative number means the deadline was missed. Each run also passed the minimum path and transition checks.

| Primary clock | Compact · rank offsets | General · single width |
| ---: | ---: | ---: |
| 23 MHz | +805.4 | +1,148.0 |
| 23.8 MHz | +74.7 | +417.3 |
| 23.9 MHz | −13.2 | — |
| 24 MHz | −100.4 | +242.2 |
| 24.2 MHz | — | +70.1 |
| 24.3 MHz | — | −15.0 |
| 25 MHz | −933.7 | −591.1 |

The closest measured common pass was 23.8 MHz. The minimum margins were +35.9 ps and +41.5 ps. The [compact report](reports/32-mhz23.8.rpt) times scanner mask bit 5 to the decoder quotient. The [general report](reports/33-mhz23.8.rpt) times a path inside the selected packet. The setup-limiting pair is rising to falling in each case. Endpoint names alone cannot identify every internal gate's role.

## Unresolved

With only pin loads, compact and general favor the rank-offset variant at 25.80 and 25.74 MHz. Changing the wire model reverses the general choice. The different winners are provisional until placement and routing. Neither estimate covers an actual clock tree, process corners, off-chip reset release, memory access delay outside the mapped logic or analog side channels. The ordered enumeration covers all intervals. Full cold starts, adverse inputs and mapped Boolean replays cover selected cases. No universal equivalence or physical frequency claim follows.
