# The twelve-pulse collector

For the Forge model, the **best constant advance depends on plume width alone**. The optimal heat value depends on both width and cooling. Each result is for the twelve available widths, every finite positive heat half-life and any real constant advance modulo one turn. The angular result uses an exact finite certificate. Only the numerical sweep uses floating point.

## Assumptions

Twelve equal patches, zero initial heat, twelve unit pulses equally spaced in time. The first pulse is centered on patch A. A uniform plume of fixed width deposits its share in proportion to angular overlap. Heat decays independently on each patch and each dose adds the same numerical heat increment. The objective is the largest post-pulse heat index over all patches and all twelve pulses, subject to **one unit total on every patch after pulse 12**. An earlier hit on every patch is insufficient.

Write the plume width as 30w degrees. Write the constant advance as 30x degrees. Use q = 2^(−1/h), where h is the half-life in pulse intervals. For overlap fraction u at a patch, heat evolves by H ← qH + u. The table gives all winners in [0°,360°). Opposite directions give mirror images.

| Width | Optimal advance per pulse |
|---:|:---|
| 30° | 30°, 150°, 210°, 330° |
| 60° | 60°, 300° |
| 90° | 90°, 270° |
| 120° | 120°, 240° |
| 150° | 150°, 210° |
| 180° | 180° |
| 210° | 150°, 210° |
| 240° | 120°, 240° |
| 270° | 90°, 270° |
| 300° | 150°, 210° |
| 330° | 30°, 150°, 210°, 330° |
| 360° | Any angle, including 0° |

## 1. Exclude any missed angles with exact arithmetic

At integer advance k, an equal dose occurs exactly when gcd(k,12) divides w. Function optimal in check.py verifies this equivalence directly for every width and grid step. Here is why no other angles work below a full plume.

By reflection it suffices to check x in [0,6]. Number pulses t = 0,…,11. Sector i has edges i ± 1/2, and the plume edges are tx ± w/2, reducing modulo 12. Overlap lengths are piecewise affine functions of x. Their slopes can change only at edge coincidences. All possible breakpoints for integer w are contained in

    { j/(2t) : t = 1,…,11 and j = 0,…,12t }.

These 505 ordered rational values split the half-turn into 504 open intervals. Pulse zero is independent of x. Let the residual for a patch be its summed angular overlap in sector units minus w. Zero residuals on all twelve patches are equivalent to equal dose.

For each endpoint p/r, residual() evaluates the residuals multiplied by 2r using only integers. For each width w = 1,…,11 the only simultaneous endpoint zeros are the stated grid solutions. For each of the 5,544 width/interval pairs, continuous() finds at least one sector whose endpoint residuals have the same weak sign and are not both zero. Its affine residual is strictly signed in the interior. This excludes every off-grid angle at once. For w = 12, each pulse gives all patches 1/12 regardless of angle.

## 2. Why the hottest moment occurs at the end

For a grid step k define f(i) to be twice the overlap in sector units at offset i. Thus f is 0, 1 or 2, and the deposited share is f/(2w). In coordinates moving with the plume, heat at relative position i just after pulse n is

    H_n(i) = [sum over j = 0,…,n−1 of f(i + jk) q^j] / (2w).

The next pulse adds a nonnegative term at each relative position. The maximum therefore cannot decrease. The physical patch that achieves the maximum can change. Forge's final reading equals the peak over the run for all feasible solutions, including a full plume.

## 3. Prove the heat ranking for every 0 < q < 1

At each feasible k, list the twelve integer dose histories from newest to oldest. Their entries sum to 2w. Each row a gives a terminal heat polynomial with coefficients a_j/(2w). The script proposes the lexicographically largest row at each speed, then chooses the least of those rows as a candidate v. Lexicographic order is only a way to propose witnesses.

For histories a and b let d_j = a_j − b_j, S_m = d_0 + … + d_m and T_m = S_0 + … + S_m. Because S_11 = 0, summing twice gives the exact identity

    Σ d_j q^j = (1−q)^2 Σ T_m q^m + (1−q) q^12 T_11

where both sums run from 0 through 11. If all T_m are nonnegative then a is at least as hot as b throughout (0,1). If also a ≠ b, at least one T_m is positive and the inequality is strict.

The script checks two facts separately for every width.

* For every winning step, v occurs as one of its histories and dominates every history for that step by the double-sum test. Its peak is exactly the heat of v.
* For each other feasible step, the proposed witness differs from v and dominates v by the same test. Even this one patch exceeds the winning peak. There is no need to know which patch is hottest for that step.

These finite checks certify all ties and exclude all remaining advances for every finite positive half-life.

## 4. Two useful examples

For a 150° plume only ±30° and ±150° are feasible. At 30° the hottest patch J receives five consecutive 1/5 doses at pulses 8 through 12. At 150° it receives five doses on 3, 5, 8, 10 and 12. The two peaks are

    P30  = (1 + q + q² + q³ + q⁴)/5
    P150 = (1 + q² + q⁴ + q⁷ + q⁹)/5.

Compare corresponding powers in order. The second list is more spread out in time and gives strictly lower heat for 0 < q < 1. At h = 3 the two values are 0.664102263 and 0.470047184.

For a 300° plume, the tempting ±60° step loses to ±150°. Its excess peak is q⁴(1−q)²/20, strictly positive even when rounded displays look identical. At h = 3 the peaks are 0.415064 and 0.414219.

## Scope and replay

Run `python check.py` in this directory. To write a new sweep, use `python check.py replay.csv`. The included sweep.csv contains all 2,880 runs on the original controls. The two boolean columns use 1 for true. The printed peak numerator lists twelve coefficients in ascending powers of q, from newest pulse to oldest.

For a pulse rate of f pulses per second and forward advance a degrees per pulse, the smallest nonnegative compatible speed is af/6 RPM. Adding 60f RPM adds one complete turn between pulses. At a given physical thermal half-life in seconds, multiply by f to obtain h. No pulse rate is inferred. Finite exposure during rotation, off-center initial alignment, conduction, changing carbon chemistry and nonlinear heat loss could change the winners. The calculation predicts a relative heat index, with no measured temperature or film yield.
