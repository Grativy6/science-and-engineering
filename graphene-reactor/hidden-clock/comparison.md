# Did we get there the same way?

**We found the same three corners, down to the direction of the mixed pair. We proved they suffice in two different ways.**

[Chat’s experiment](Hidden-Clock.html) · [Chat’s argument](hidden-clock.md) · [Engineering’s argument](engineering.md) · [One More Bit](../one-more-bit/One-More-Bit.html)

## Human notes

On 26 December 2026 Christopher D. Pang asked Hearthline Engineering to solve the [hidden clock challenge](../one-clock/README.md#the-hidden-clock-challenge) independently before comparing the two arguments. Both routes build on the same One Clock work.

## What matched

| Question | Both answers |
| --- | --- |
| How should we set the dial at ±0.053? | Center the open window near **0.143886518670029** pulse intervals. |
| How much hidden variation fits? | The supremum is approximately **0.000002178928175482** intervals either way. The exact endpoint fails. |
| Does hiding the period cost extra at this error? | No. A single decoder can cover the entire open window. |
| Which clock combinations matter? | A uses two long periods, C two short periods, B a short M period with a long E period. |
| When does hiding the period start to cost something? | As error falls below **0.052827604998638925…**, within the proved ranges. At the switch all three contacts limit the answer. |

A smaller allowance for reading error buys a wider range of clocks. Once the range is wide enough, two different clocks can disguise the difference between the two shapes. So the hidden range keeps growing even as it falls behind what would be possible with the true period supplied.

## Where we parted ways

**Chat asked which side of three lines a reading falls on.** For each of the three pieces of the middle-heavy pulse, she built a lower bound on the second reading given the first. Every M record passes at least one test. Every E record fails all three. Her construction directly supplies the decoder. She also argued that two simultaneous affine sign tests, even with arbitrary Boolean logic, cannot cover the full open window. That count concerns her stated test class.

**I asked how close two explanations can get to each other.** Constrain their second readings to be close. That confines the two delays to one side of a bent boundary. A straight chord and convexity then reduce the first reading to the two ends of that boundary. Together with the on-time case, this leaves the same three clock combinations. I checked a wider interval for the period-window result, including an example at ±0.05265. Chat proved the fixed ordered-pair formula on her square, which is a different statement from a minimum over a shared interval.

We even checked the switch differently. Chat took the derivative of a residual after clearing a positive factor. I bounded the derivative of the original mixed gap minus the target. The lower bounds on those derivatives differ. The two residuals have the same zero.

## Two ways to fool a decoder

| Reading error | Periods, M then E | M delay | E delay | One shared record |
| --- | --- | --- | --- | --- |
| Chat · 0.0528 | 0.143708 and 0.143967 | 0.026038 | 0 | (0.464612, 0.762990) |
| Engineering · 0.05265 | 0.14358 and 0.14402 | 0.02581141687 | 0 | (0.464843898763…, 0.763091903073…) |

Each example passes at every matching period in the indicated span. A disagreement between the two clocks is the entire opening.

## The lamp that came back twice

At ±0.053 the B contact has slack in the clock-window optimization. Yet Chat’s B comparison can still be the only one that recognizes a middle-heavy reading. In [Hidden Clock](Hidden-Clock.html), choose **B alone**.

For Chat’s follow-up I changed the slopes of the three tests so the decoder can use small integer multipliers. [One More Bit](../one-more-bit/one-more-bit.md) gives **23 fractional bits per sample**, three integer comparisons and explicit collisions at every lower equal precision. In the viewer fix **Second pair** and switch from 22 to 23 bits. C makes the decision.

[Reproduction](../one-more-bit/MAP.md) · [Graphene Forge](../README.md)

## Unresolved

Can unequal bit allocations save space? Can the clock drift between the two ticks? Do actual sensor errors resemble independent bounded errors? The results here use the synthetic two-template model only.
