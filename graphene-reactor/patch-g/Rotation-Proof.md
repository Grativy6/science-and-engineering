# What patch G hides

[Patch G explorer](Patch-G.html) · [Centered proof](../analysis/PROOF.md) · [Related phase study](../half-a-patch/the-middle.md)

The calculation uses the Forge drum's linear heat index with independent cooling. The first pulse is centered on patch A. After each equally spaced pulse the new reading is the previous reading times q, plus that pulse's dose, where q = 2^(−1/h) and h is the positive finite half-life in pulse intervals. All initial readings are zero. The objective is the maximum over all patches and pulses under equal cumulative dose.

## 1. Same drum, same pulses, two thermometers

Keep 12 pulses, a uniform 300° plume and the original 30° patch boundaries. The unexposed arc spans 60°. For the grid steps below, each 15° half is either fully illuminated or entirely skipped. For both resolutions report heat per original patch area. A lit half receives 1/20 of a pulse on half the area, giving a local increment of 1/10 in those units. Every half gets exactly ten full hits.

At 60° the first and seventh pulses miss both halves of G. At 150° the first pulse still misses all of G. Pulse 6 misses its upper-angle half and pulse 8 misses its lower-angle half. Write a pulse's age as the number of pulse intervals since that pulse, counted at the end. Define

    S = (1 + q + ... + q^11)/10.

| Reading | Peak at 60° | Peak at 150° |
|---|---|---|
| Original 30° patch mean | S − (q^11 + q^5)/10 | S − (q^11 + (q^4+q^6)/2)/10 |
| Hottest 15° half | S − (q^11 + q^5)/10 | S − (q^11 + q^6)/10 |

G attains each peak. For 150° the two halves have distinct readings. One half has six consecutive hits at the end, the other has four. For 60° they each have five. Comparing 60° and 150° on the whole patch gives

    P60 − P150 = q^4 (1−q)^2 / 20 > 0.

Splitting each patch, with every pulse unchanged, reverses the ordering

    P150 − P60 = q^5 (1−q) / 10 > 0.

At 150°, the two hottest half-patches meet at the G/H boundary. A 15° shift of all the original patch boundaries would expose the same hot region in one 30° measurement. No reaction model is needed for this effect.

The equal-dose Forge settings are ±30°, ±60° and ±150°. To see this, let k be the integer step in 30° units and g = gcd(k,12). Each center in a residue class gets g visits. The shadow weights are ½, 1, ½. For g=1 and 2 the sum per patch is 2. For g≥3 the center alone contributes at least 3. Reflection pairs the two signs.

The checker verifies the peak formulas against every eligible grid row and excludes ±30°. In a frame moving with a whole-patch advance, each pulse adds one more nonnegative term to each relative position's heat history, so the maximum cannot decrease. This also holds on the refined grid. Thus the terminal peaks are the peaks over the whole run.

## 2. A general optimum for the hottest point

Let a circle receive P instantaneous uniform pulses of angular width W, where 0 < W < 360°. Advance by the same angle after each pulse. Demand equal integrated dose at every angular location, ignoring measure-zero boundary conventions. Use half-open arcs to resolve ties. Then m = PW/360° must be an integer. Whenever this holds, an advance of W or −W minimizes the hottest local reading for every 0 < q < 1. Other advances may tie.

**Proof.** Equal coverage implies the first angular Fourier coefficient of the sum of the arc indicators is zero. A single proper arc has nonzero first coefficient (in radians, its magnitude before normalization is 2 sin(W/2)). Hence the geometric sum of the P rotations vanishes. The advance is nonzero modulo one turn, and P advances make a whole number of turns. Thus all cyclic shifts of any location's binary exposure record occur at locations on the circle.

Read a location's P hits and misses from newest to oldest. Subtract m/P from each entry. The sum is zero. Begin just after a minimum of the cumulative sum, wrapping around. Each prefix of this cyclic shift has nonnegative adjusted sum. It follows that some location has at least ceil(jm/P) hits in its most recent j pulses, simultaneously for every j from 1 through P.

If A_j counts the hits in the most recent j pulses, heat in units of one full local hit is

    (1−q) Σ_{j=1}^{P−1} q^(j−1) A_j + q^(P−1) A_P.

All weights are positive. Replacing A_j by ceil(jm/P) therefore lower-bounds the worst reading of any feasible advance. At advance ±W the j most recent arcs lay end to end around the circle. Every point gets either floor(jm/P) or ceil(jm/P) hits. This attains the bound, including for the maximum over earlier pulses by the same moving-frame argument. The argument works with any nonincreasing, nonnegative weights by age.

For W=300° and P=12 the two directions give ±60°. The 15° cells in part 1 already resolve all boundaries of the eligible 12-pulse runs. With separate 15° readings, the bound is attained. The theorem also applies directly to whole-patch steps when the footprint consists of whole patches. For a plume centered on a patch, this happens when the width is an odd number of patches.

## 3. Keep a gap of two patches and change the patch count

Take N patches, N pulses, and a centered plume N−2 patches wide. Here the **angular width changes** with N. The following results concern integer strides modulo N. When N is odd the footprint covers only whole patches and the proof in part 2 gives ±2 as an optimum. For even N ≥ 8 some feasible stride always beats ±2.

To see the even case, write N = 2n. A shadow centered at a patch has missing doses ½, 1 and ½ on three consecutive patches, in units of a full hit. More discounted missing dose means less heat. Each history's heat is the sum of all possible hits minus its discounted missing dose, divided by N−2. Feasibility requires gcd(k,N) in {1,2} by the same residue argument as part 1.

For any stride with gcd 2, the smallest discounted missing dose is D = q^(n−1) + q^(2n−1). The central skips repeat n pulses apart. Histories with two pairs of partial skips average two full-skip histories and cannot be hotter.

For a coprime stride k let t be the smaller of its two signed inverse residues mod N, so 0 < t < n and kt ≡ ±1 mod N. If the central skip has age j, the half-skips have ages j−t and j+t modulo N. Within each range without wrapping, the discounted sum decreases with j. Check j = t−1, N−t−1 and N−1. The first is greater than the last because t < n. The other two give

    B(t) = q^(N−t−1) + (q^(N−2t−1) + q^(N−1))/2
    C(t) = q^(N−1) + (q^(t−1) + q^(N−t−1))/2.

The smallest missing dose is min(B,C). This gives a general solver. Choose the largest of D and these minima. When 3t ≥ N, B ≥ C and

    C(t) − D = q^(t−1) (1−q^(n−t))² / 2 > 0.

For even n ≥ 4 take t = n−1. For odd n ≥ 7 take t = n−2. Both choices are coprime to 2n and meet 3t ≥ N. In the remaining case N=10, t=3 gives C > D and

    2(B−D) = q³(1−q)[(1−q)(1−q²)+q⁴+q⁵] > 0.

In particular, for N divisible by four, N ≥ 8, the stride k=n−1 is its own inverse. It beats the two-patch stride by q^(n−2)(1−q)²/[2(N−2)] in peak heat. Other strides may improve on n−1. At N=12 it gives exactly the gap in part 1.

## 4. Keep 300° and change both the patches and pulses to 24

With 24 equal patches, 24 pulses, a centered plume and whole-patch advances, only ±60° and ±75° can be optimal. Their hottest histories have the following skipped dose by age, measured in full-hit units.

| Advance | Whole skips | Half skips |
|---|---|---|
| 60° | 5, 11, 17, 23 | None |
| 75° | 13, 18, 23 | 4, 8 |

The crossover occurs at q ≈ 0.5310982641 or h ≈ 1.095351101 pulse intervals. Below this half-life ±75° wins. Above it ±60° wins. They tie exactly at the root. This comparison involves twice as many pulses as part 1.

**Verification.** Run `python check_rotation.py` with Python 3.9 or later. The script compares polynomials by substituting q=x/(1+x) and multiplying by (1+x)^d for a polynomial of degree at most d. Nonnegative coefficients certify nonnegativity on 0<q<1. A nonzero polynomial with those coefficients is strictly positive there. The script verifies all proposed peak rows, all losing strides against 60° apart from 75°, and exactly one sign change for the transformed difference of the two finalists. Descartes' rule of signs and a rational sign bracket give exactly one crossover. The decimal display comes from bisection.

These are statements about spatial averaging and the assumed cooling rule. The model omits conduction between cells, finite pulse duration, adhesion and growth. A physical sensor or thermal diffusion length would determine which averaging scale fits an experiment.
