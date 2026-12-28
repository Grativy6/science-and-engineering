# Both Edges · what changed and what stayed fixed

[Viewer](Both-Edges.html) · [Schedules](README.md) · [Validation](README.md#replay)

This experiment changes how a single phase lane is clocked and how its final integer division works. It keeps the [Pocket Guide](../pocket-guide/design.md) image byte for byte, all sixteen route boundaries, the stock labels, the one-read launch and the ordinary authorization gate. The two formats are separate builds. All comparisons below are digital simulations.

## Clock periods versus work

Launch is rising edge 1. A reply at rise N spans N−1 full periods from launch. Private work counts transitions until a candidate owner or a private error appears. The guide launch is included. For both clocking choices the subsequent rising-edge work is one register capture, one neutral arming edge and nine rising edges through the permitted reply.

| Reader | Divider | Private transitions | Rising-only reply | Two-edge reply |
| --- | --- | ---: | ---: | ---: |
| Compact | One bit at a time | 2,034 | 2,045 | 1,028 |
| Compact | Leading bit then bit pairs | 2,018 | 2,029 | **1,020** |
| General | One bit at a time | 1,945 | 1,956 | 984 |
| General | Leading bit then bit pairs | 1,929 | 1,940 | **976** |

The [control](contrast.py) restores the original 33-step divider in the new design, including the same capture register. The original Pocket Guide shipped without that extra register, at 2,044 and 1,955. The new division saves sixteen steps. The registered handoff costs one rising edge, giving a net saving of fifteen steps against the published rising-only reader.

### The digit calculation

Take a nonnegative 33-bit dividend and a valid span d between 1 and 256. Start with remainder zero. Consume the leading bit once. For each next pair b, compute x = 4r + b. Since r < d and 0 ≤ b < 4, we have 0 ≤ x < 4d. Compare x with d, 2d and 3d. The largest passing multiple gives the next base-four digit q. Subtract qd to leave the next remainder. The invariant is that the prefix already consumed equals its quotient times d plus r. Thus one initial step and sixteen pairs give precisely the 33-bit result. The [compiled check](digit.cpp) exhausts all 512 leading cases and all 131,584 legal pair cases. The local proof assumes a positive span. Invalid owner candidates still face qualification and refusal checks.

### Why two banks still share a lane

[The source transformation](ddr.py) converts the specified private sequential blocks to one next-state function each. A logical state bit is the XOR of its rising and falling registers. On a rise, the rising register takes the desired next value XOR the held falling register. The opposite happens on a fall. XOR with the held register reconstructs the intended next state after either update. No register has two drivers. The arithmetic, packet scanner, recovery and read-only guide are single instances. The price is storage plus logic and a shorter settling time.

Reset clears the opposite-edge banks. A priming flag prevents a fall from launching work before the first rise. The guide row loads once on that first rise. The output gate still operates on rising edges. A new status register separates the private result from permission. A binding loss, stop or word substitution sampled in the protected handoff prevents acceptance. After arming, the pre-existing owner and permission checks still apply, including the final grant veto.

For S private steps, the candidate appears on private edge S. The rising-only capture tick is S+1. With both edges the capture tick is ceil(S/2)+1. This distinction matters for an odd S. Compact finishes privately on fall 1,009, captures on rise 1,010 and arms on 1,011. General finishes privately on rise 965, holds through the intervening fall, captures on 966 and arms on 967. One initial timing prediction rounded that odd case down. The circuit was correct and the checker was corrected.

Across the entire two-edge window, the compact reply is on rise 1,020 after 1,019 falling edges. General uses rise 976 after 975 falling edges. Only 1,009 and 964 of those falls respectively advance the private state toward a result. Idle holds and grant-side clocks are not useful private work.

## Why the rising-only run missed

The guide keeps two markers on each route. They partition each route into three parts. Summing the three original work lengths at the busiest route gives 3,297 compact and 3,111 general ticks. Even an unrestricted, exactly balanced cut needs at least ceil(3297/3) = 1,099 or ceil(3111/3) = 1,037 steps in some part. This already misses 1,024 before any setup or recovery.

Even if we pooled all 32 markers and moved them between the original routes at zero cost, a route of length L needs at least ceil(L/1023)−1 markers to keep all parts below the limit. The [integer sum](bounds.py) is 44 compact and 34 general. This bound assumes the same work per route, the same whole-section scan and the same 48-bit marker representation. A different counting algorithm, representation or restart policy can change those assumptions.

## Would the two-edge implementation win on a device?

Ignoring reset alignment, elapsed time is (N−1)/frequency. For the 17-step design the two-edge clock must exceed 1,019/2,028 of the rising-only clock for compact and 975/1,939 for general. Those are about 50.25% and 50.28%. At exactly half frequency the two-edge version loses ten rising-only periods for compact and eleven for general.

The [synthesis pass](structure.py) checks the ROM contents and counts generic flip-flop bits after memory expansion, hierarchy flattening and optimization. Both temporary banks can make otherwise removable high bits survive synthesis. The totals cover the full designs, including control and arithmetic state. They are not raw physical cell sizes. The ordinary gate itself has only rising clock inputs in all four main builds.

## Unresolved

The register and memory counts say nothing conclusive about achievable clock rates. Duty-cycle distortion, setup and hold constraints on both edges, read delay, reset recovery, glitches and switching power require a technology target. The traces assume trusted storage and private intermediate observations. No physical leakage claim follows. The 1,024 active-step question remains open beyond this scan family.
