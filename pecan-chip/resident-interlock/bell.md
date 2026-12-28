# Already Ringing

[Open the simulation](Already-Ringing.html) · [Evidence](reports.md) · [Previous condition](post.md)

## A ring that never happened

Open **Contact** and leave all six contact samples high. The owner has asked to see a blink proposal only after the next ring. The sampling path needs two clocks to deliver a reading.

| What the timer sees | First | Second | Third | Fourth | Fifth | Sixth |
|---|---:|---:|---:|---:|---:|---:|
| Physical input | 1 | 1 | 1 | 1 | 1 | 1 |
| Empty stages read as high | 1 | 1 | 1 | 1 | 1 | 1 |
| Empty stages read as low | 0 | 0 | 1 | 1 | 1 | 1 |

The lower path creates its own low then sees a high. The owner can inadvertently approve an event that never arrived. Starting at high removes that source of a false low. One actual low and a later high must reach the timer before launch. The owner still has to press on the correct card. This polarity is specific to waiting for a low followed by a high.

The two-stage high initial value and a reference with two additional validity bits agreed on the full tested interface in the sampled proof. Both also agreed on all 8,266 directed trials. The zero-filled variant produced 398 extra starts. Of those, 384 came from the 8,192-case matrix. The balance came from other histories. This is a count in a particular suite, not a physical error rate.

A pulse entirely between samples can be missed. The event input is designed to await a detectable level. The independent stop contact has different timing and can clear a selected grant between samples. A disconnected sensor clears its permission. The simulation gives no electrical settling or pulse-width guarantee.

## A distinct, small resident decision

Two protected local three-bit features, u and v, feed a synthetic signed policy. The loaded byte E4 hex contains four two-bit fields, read from the least significant end. They are 0, 1, −2 and −1. For this bench the decision rule is a + b × u + c × v + d > 0, or u − 2v − 1 > 0 for E4. A tie stays quiet. A dedicated command selects the blink route for A or B. Neither natural language nor any question token enters this circuit.

In the compact circuit a request needs only floor(u / 2) > v. Since the values are unsigned integers, this is equivalent to u ≥ 2v + 2. The reduction is valid while the protected loader actually enforces E4. The full signed calculation is the reference. The helper's independent draft can change every clock. The launch stores a decision for the original recipient. Moving the selector or changing the two inputs later cannot change that reviewed action.

The owner condition, complete review, new button press, grant retirement, exact journal readback and last veto still apply. The blink receipts are 11402 or 51402 hex. Both require 01401 open. A spent grant cannot be reused by loading the same resident. An independent authority for the keys, contact and private feature pins is assumed.

## Four images answer every question identically

Try **Identity** and move from E4 to A5. The 64-answer grid stays still. The idle output changes.

| Byte in hex | a | b | c | d | Actual idle bits |
|---|---:|---:|---:|---:|---|
| E4 | 0 | 1 | −2 | −1 | 00 |
| A5 | 1 | 1 | −2 | −2 | 01 |
| 66 | −2 | 1 | −2 | 1 | 10 |
| 27 | −1 | 1 | −2 | 0 | 11 |

The constant a + d is −1 in each case. All 256 images give only 53 different complete decision grids. The two probes (6, 2) and (7, 3), answered yes and no respectively, select exactly these four images. No single probe does that. These are the only two probes that isolate this class, up to order. Even the complete grid cannot distinguish its members.

Loading every possible byte for both recipients exposes a second observation. The direct image comparator admits E4 alone. The two-probe control passes all four to the idle test. When that test reads the actual first field, only E4 reaches the open port. If the control instead forces the idle result to zero, all four reach the open port and all four can spend a grant on a valid press. This last variant deliberately changes two checks. The intended reader retains the direct image check.

For this miniature, direct readback plus a controller that owns all write and selection paths gives better evidence than any number of blink answers. A real model has a much larger image and other execution state. This experiment does not establish its identity.

## Cost of the sampled design

| Block | Flip-flops | Cells A / B | Library area A / B |
|---|---:|---:|---:|
| Enrolled comparison head | 0 | 5 / 5 | 4.256 / 4.256 |
| Signed programmable head | 0 | 120 / 117 | 137.788 / 135.394 |
| Two high-filled sampling stages | 2 | 5 / 5 | 11.970 / 11.970 |
| Separate sample-validity reference | 4 | 10 / 10 | 23.674 / 23.674 |
| Integrated compact reader | 58 | 691 / 669 | 1007.342 / 992.978 |
| Integrated programmable reference | 60 | 760 / 772 | 1088.472 / 1103.368 |
| Integrated zero-filled control | 58 | 691 / 670 | 1006.810 / 993.244 |

A and B reverse source order. Synthesis can share gates, so standalone costs should not be summed. The integrated figures include the small image loader, action table, helper selection, event condition, sampler, scoring, review and grant controller. The helper computation, local sensors, actual Ember parameters, protected enrollment provision, memory array, routing and electrical qualification are extra. The pricing uses the same local interface with laboratory probes removed.

## Unresolved

A relay connected in place of the physical contact can still play a plausible sequence. The same problem applies to the feature pins and to a claimed resident on a substituted memory bus. The gate needs real ownership of the route. The smallest decision logic by itself cannot supply that evidence or make a standalone receipt independently verifiable.
