# Between Ticks

[**Download the offline experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/between-ticks/Between-Ticks.html) · [Proof and state ranges](reachable.md) · [All 210 pairs](conflicts.csv) · [C decoder](reachable.h) · [Checks](MAP.md)

**The first reading disappears. What must the detector remember until the second one arrives?**

[Split Ticks](../split-ticks/README.md#the-reachable-records-challenge) samples 22 bits first, then 23 bits. Its compact implementation needs 20 bits to preserve the exact decision on every possible code pair. Some of those pairs can never arise from either pulse. If we need the right answer only for reachable records, **exactly 21 states suffice. Five bits can hold them.**

## Try merging two states

Save [Between-Ticks.html](Between-Ticks.html) using **Download raw file** on GitHub, then open the saved file in your browser. The full viewer works offline.

1. Start with states 0 and 1. The two first codes differ by one. The second code is identical.
2. Choose **Use left for both**. Now choose **Use right for both**. Which pulse is misread each time?
3. Choose any other pair of states. Expand **Inspect the two histories** to see the clock periods, delays and pre-rounding errors that make the second readings match.

| Possible pulse history | First code | Five saved bits | Second code | Required label |
| --- | ---: | ---: | ---: | --- |
| Middle-heavy | 1153925 | 00000 | 5432409 | M |
| Ends-heavy | 1153926 | 00001 | 5432409 | E |

The two histories require opposite decisions. If their first codes leave the same state, the next step has identical inputs in both cases. It cannot choose correctly for both. There are 21 representative first codes, and **every pair** has such a conflict. That rules out four bits, even if we redesign the decoder completely.

The upper bound uses 21 ranges of first codes. Each range has a cutoff for the second code. The [implementation](reachable.h) uses 160 bytes of fixed table data on the tested platform. Five bits count only the state retained between ticks. Both sensor readings still use the original 45 fractional bits in total.

## Play without a browser

Put [play.cjs](play.cjs) beside the [HTML](Between-Ticks.html) and run with Node.js 18+. The first two commands select pairs of states. The third takes two raw codes. The last checks the full set of examples.

```sh
node play.cjs 0 1
node play.cjs 12 19
node play.cjs codes 1153926 5432409
node play.cjs check
```

For the [exact checks](check_reachable.py), use Python 3.9+ with the standard library and the neighboring [One Clock arithmetic](../one-clock/check_one_clock.py). From this directory run `python -B check_reachable.py` and `python -B witnesses.py`. The [map](MAP.md) explains what each one establishes.

## The table-free challenge

**Can the detector keep five bits and dispense with the lookup tables?** 🍑 Keep the same two synthetic pulse shapes, delay and error bounds, hidden period, binary grids and zero-error requirement. Constants are allowed. Give a compact rule that generates the ranges or computes the saved state and decision directly. Count the work it needs at each tick.

Five bits give 32 possible values. Is there an advantage to using more than 21? Can you keep the minimum number of states as well?

[**No Tables**](../no-tables/README.md) answers the challenge with [two arithmetic designs](../no-tables/arithmetic.md), a [five-bit controller](../no-tables/five_bit.sv) and a [source tag](../no-tables/tagged_ticks.sv). [What survives when both ends lose power?](../no-tables/README.md#the-power-cut-challenge)

[Split Ticks](../split-ticks/README.md) · [Hidden Clock](../hidden-clock/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang, 26 December 2026. This result concerns an idealized detector. It provides no measurement of timing, power or silicon area.*
