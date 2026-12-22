# The middle of half a patch

[Phase explorer](Half-a-Patch.html) · [Centered proof](../analysis/PROOF.md) · [Related resolution study](../patch-g/Rotation-Proof.md)

The initial shift φ runs from 0° to 15° toward B. Use the Forge convention, first center φ, next center φ + advance. Each of twelve pulses deposits a unit uniformly over 300° on a cold drum. Each sector keeps a fraction q = 2^(−1/h) of its previous heat, with h the half-life in pulse intervals. There is no heat flow between sectors. The objective is the largest sector reading after any pulse under equal cumulative dose. All values are relative.

## The two events

At h = 3 and a positive 150° advance, G cools as the first center moves toward B. H warms. First they tie, then H catches the peak of the 60° run.

| First shift | Hottest at +150° | Peak at +150° | Peak at +60° |
|---:|:---:|---:|---:|
| 0° | G | 0.414219427 | 0.415063914 |
| 9.888050° | G and H | 0.409379218 | 0.415063914 |
| 12.273386° | H | 0.415063914 | 0.415063914 |
| 15° | H | 0.421561940 | 0.415063914 |

The middle two rows are evaluated at the exact angles below. The first is the minimum peak for the positive 150° advance. The second is the unique tie of the two advances on this half-patch.

## Follow the 60° shadow

Write b = 1/2 − φ/30° and a = 1 − b. Each pulse misses one sector completely. It also misses fraction b of the preceding sector and a of the following sector. A full hit adds 1/10. With twelve equally spaced sectors the heat field shifts by an integer number of sectors each pulse for the advances considered here. In the frame of the plume, each new reading contains every term of the preceding reading and one extra nonnegative term. The maximum is therefore attained at pulse 12.

Measure the age of pulse 12 as zero, pulse 11 as one, and so on. Write D for the sum of the missed fractions weighted by q to the power of age. The terminal heat at a sector is

    (1 + q + … + q¹¹ − D) / 10.

**Smaller D means hotter.** For ±60° each central miss repeats after six pulses. The smallest possible missing sum is D₆₀ = q¹¹ + q⁵. G attains it. The sectors with fractional misses take convex combinations of pairs of full-miss histories, so none gets hotter.

For +150°, the step is five sectors, and 5 × 5 = 1 modulo 12. Moving one sector around the drum advances the central-miss time by five pulses modulo 12. When its own full miss has age j, the sector's total missing sum is

    D(j) = q^j + a q^((j+5) mod 12) + b q^((j−5) mod 12).

Within each of 0…4, 5…6 and 7…11 the exponents all increase with j. Only the last j in each range can minimize D. Eliminate 4 because D(4) − D(11) = b(q⁴−q⁶) + a(q⁹−q¹¹) > 0. Two candidates remain.

    G  ·  D(11) = q¹¹ + a q⁴  + b q⁶
    H  ·  D(6)  = q⁶  + a q¹¹ + b q

Thus G's heat falls and H's rises linearly with φ. Their maximum has a corner where they meet. Put A = q⁴ − q⁶ and B = q − q¹¹. Then D(11) − D(6) = aA − bB and B > A > 0. The minimizing angle follows from aA = bB.

    φ_best = 15° × (B−A)/(B+A)

G's missing sum exceeds D₆₀ throughout the interval because their difference is q⁴(1−q)(a−bq) > 0. Only H can cross the 60° peak. Subtracting its missing sum from D₆₀ gives

    10 × (heat of H at +150° − peak at 60°)
        = q⁵(1−q) − b q(1−q¹⁰).

Set this to zero. For S = 1 + q + … + q⁹,

    φ_cross = 15° − 30° × q⁴/S.

This lies strictly between the best angle and 15°. In particular the 150° reading starts below the 60° peak, falls, and only then rises past it. Straight interpolation between the two endpoint peaks misses the change of sector.

## The cooling dial

| Half-life | Best shift for +150° | +150° ties 60° | −150° ties 60° |
|---:|---:|---:|---:|
| 0.5 | 14.566891° | 14.912109° | 9.000000° |
| 1 | 12.426273° | 14.061584° | 5.000000° |
| 2 | 10.370426° | 12.732440° | 2.573593° |
| 3 | 9.888050° | 12.273386° | 1.725200° |
| 5 | 9.731962° | 12.026033° | 1.038059° |
| 10 | 9.787422° | 11.954910° | 0.519652° |

The positive crossing decreases throughout Forge's 0.5–10 dial. Beyond it, the crossing reaches a shallow minimum near 11.954056° at h ≈ 11.365956, then approaches 12° from below. As h tends to zero, it approaches 15°. These are limits. At q = 1 all equal-dose runs finish at the same heat.

To check the turn, differentiate q⁴/S with respect to log q. Its derivative has the sign of 4 − μ, where μ is the mean of j = 0…9 with weights proportional to q^j. The derivative of μ with respect to log q equals the strictly positive variance of j. Thus μ rises from zero to 4.5 and passes 4 exactly once.

## Reverse just the rotation

Keep the positive shift, but change the advance from +150° to −150° (210°). Reflection swaps a and b in the minimum calculation. Now G stays hottest because bA − aB < 0. Its missing sum is q¹¹ + b q⁴ + a q⁶. Equating this to D₆₀ gives

    φ_reverse = 15° × (1−q)/(1+q).

At h = 3, positive and negative rotation yield opposite advice all the way from 1.725200° to 12.273386°, excluding the ties. Reflection preserves the answer when both the initial shift and advance reverse.

**All twelve grid advances.** If k is the advance in 30° units, the full misses repeat gcd(k,12) times on each visited sector. A value of three or more rules out equal dose, which requires two full misses' worth on each sector. Values one and two both work since a+b = 1. This leaves ±30°, ±60° and ±150°. At ±30°, the sector whose central miss has age 10 has D ≤ q¹⁰ + q⁹ < D₆₀, so these advances lose. For interior shifts the positive 150° peak is lower than the reverse one. Its G missing sum exceeds the reverse G sum by (a−b)A, and its H sum exceeds the reverse G sum by b(B−A). Hence for 0° < φ < φ_cross the positive 150° step wins outright, with ±60° taking over past the tie. At zero the two 150° directions tie. This grid comparison makes no claim about other real-valued advances.

## Why a finer reading erases this switch

At +150° the hottest continuous region extends 30° between two neighboring shadow centers. It misses pulses 1 and 6. At ±60° the hottest region extends 60° and misses 1 and 7. These plateaus follow from the same missing sums at sector boundaries, where each open 30° interval has one history. Any uniform partition with sector width at most 15° has at least one whole sector inside each hottest plateau at every phase. With heat normalized per 30° of surface, the finer readings therefore give 60° the advantage for every shift. This describes the model's spatial averaging. How much of a physical drum shares heat between pulses is still an experimental question.
