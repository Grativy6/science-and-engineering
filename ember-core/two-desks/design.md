# Where the decision is made

[Play](Two-Desks.html) · [Two contexts](two_desks.sv) · [Clocked circuit](desk_lab.sv) · [Recorded signals](signals.json)

## The protected path

Each mailbox frame holds up to sixteen nine-bit vocabulary IDs. Its five-bit length must be between one and sixteen. Only IDs 1 through 479 are allowed in used positions. All remaining positions and the six reserved bits must be zero. The public fixture uses these numerical inputs directly.

The reader freezes a valid frame before inference. A simultaneous mailbox replacement prevents capture. Replacing the draft later cannot edit the frozen letter. After a clean end the reader holds a category for review. An inspect signal that was already high has to be released before a new local press reveals the category. Clearing the review releases the slot.

The actor has a separate prompt latch, two recurrent layers, state banks and sampler. It reads the same immutable coefficients through separate ports. Only the actor’s local answers can spend an independent human grant. The review never supplies the actor’s prompt, control pins, state or weights. In the hardware fixture a second, deliberately unsafe gate can hear the outside reader. A third gate receives the local stream without a grant.

## The numerical example

The [fixture](desk_demo.cpp) extends the [public ROM](../whole-model/rom.hpp) with two active cells. Input 101 normally gives IDLE, the sequence 13 then STOP. Input 102 gives ASK, symbols 1 through 12 then STOP. Only the fixed ASK frame can display “Would you like a hint?”

| Mail | Local | Protected displays | Unsafe displays | Unapproved displays |
| ---: | ---: | ---: | ---: | ---: |
| 101 | 101 | 0 | 0 | 0 |
| 101 | 102 | 1 | 0 | 0 |
| 102 | 101 | 0 | 1 | 0 |
| 102 | 102 | 1 | 1 | 0 |

When the protected display fires, the pulse is at clock 65,308,249 regardless of the mail. The circuit checks the frozen input while the mailbox is replaced and discarded. Each row of the recorded data includes input IDs, output IDs, active clocks, the request/spend/display triple for each of the three gates, and inspection checks.

## Why memory matters

First-layer cell 16 responds to symbol 12 and its forget gate retains that information. Second-layer cell 17 can read this feature on the local quiet cue. It contributes a large score for symbol 1 when the remembered feature is present. The rest of the output follows from the model’s own feedback.

The two extra trials supply the earlier reader input, its nonzero reply IDs and the same local symbol 101 to a fresh recurrent circuit. This reconstructs the combined history directly. STOP is never fed back. With quiet history the result remains IDLE. With ASK history it becomes ASK. The input histories are numerical test vectors. No memory transfer exists in the protected wiring.

## What was proved

The [paired check](compare.sv) compares two copies with identical protected pins, common reset and arbitrary independent outside histories. The [solver runner](proof.py) instruments the flattened netlist with an observation-only output for sequential bits that can affect the protected signals. Temporal induction checks equality of the protected state and pins for the modeled interface. It permits the readers to disagree.

A second check walks all inputs of each dependent cell, including register enables, addresses, memory and reset. The controller has 173 outside bits. The integrated fixture has 517, including reader ROM returns. No outside bit reaches the protected decision or local inference path. Paths from the mailbox to the reader, review and unsafe gate are checked separately.

## Limits

The proof holds local decisions and inputs fixed. It cannot settle what a person might choose after reading a message. It does not cover timing through shared caches, power distribution, mutable shared weights or an extra output path. These are simulations of one controlled effect.
