# The Handoff

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/the-handoff/The-Handoff.html) · [Read the storage proof](handoff.md) · [Replay without a browser](#replay) · [Run the checks](MAP.md)

**Can a detector wake up halfway through a measurement and finish it?** In [Lights Out](../lights-out/README.md#the-interrupted-measurement-challenge) the sender could already recover a finished result. Here it also saves what it learned at the first tick.

Two banks take turns storing a one-byte checkpoint. The third byte selects which bank to read. The previous receipt, the current attempt and the first reading’s group fit together in 220 possible states.

[![Writing C6 into A leaves the selector pointing to B. Only switching the selector to FF publishes the new result.](handoff.svg)](handoff.md#save-verify-switch-verify)

## Try the cut

Open [The-Handoff.html](The-Handoff.html) on GitHub, choose **Download raw file** and open the saved file in a browser. It works offline. All outages are simulated.

1. At **Between ticks**, choose **Cut both & boot**, then **Resume from saved work**. The first code, 1153926, has already been reduced to group 1. The original second code still matters.
2. Select **Half-written**. The new result looks complete in A. Cut power and see which bank the device trusts.
3. Move one step later. Try selector survivors **00** and **FF**. Both restarts have a complete checkpoint, but they resume at different stages.
4. Select **Second tick lost** and cut between ticks. Two valid pulses give exactly the same first reading but require opposite verdicts. The chip can close a confirmed gap without inventing a result.

## What the result costs

For this model, the sender needs **three independently programmable byte locations**. If power loss can leave any value at the addressed byte, two locations cannot guarantee recovery of an endpoint from the image alone. The [argument](handoff.md#why-two-independently-tearable-byte-locations-alone-cannot-suffice) allows redundant representations and many serialized writes. With a stronger whole-byte old-or-new guarantee, a single packed byte would suffice.

The sender uses four byte programs per completed pair in steady operation. The receiver still has separate storage. Any protected sample source is extra. Controller clocks, analog acquisition time, nonvolatile write latency and system power are different quantities.

## Replay

Save [play.cjs](play.cjs) beside the HTML and use Node.js 18+ without packages. Inputs are the interruption stage, pulse and byte that survives. The byte matters only during a program operation.

```sh
node play.cjs
node play.cjs 8 M 00
node play.cjs 8 M FF
node play.cjs check
```

Use Python 3.10+ and a checkout containing the adjacent studies for the full arithmetic and fault checks.

```sh
python -B handoff.py demo
python -B handoff.py check
```

[Check the RTL and paired receiver](MAP.md#checks) · [Sender](handoff.sv) · [Receiver](receipt_inbox.sv)

## The hold-up challenge

[Try One More Tick](../one-more-tick/README.md) · [What if the clock changes rate?](../drifting-tick/README.md)

**A peach for the next reader.** 🍑 Could a small energy reserve keep just the measurement path alive when the main supply fails?

Give the model a time scale. Decide what must remain powered, including the source of the signal, the timing reference and the final write. At which point can the detector lose power and still recover the result? Find a case where it captures the second reading but the result disappears before publication.

[Lights Out](../lights-out/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang · 26 December 2026. This is a synthetic measurement model and a simulated memory interface.*
