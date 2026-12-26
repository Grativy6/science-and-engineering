# Lights Out

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/graphene-reactor/lights-out/Lights-Out.html) · [Read the argument](lights-out.md) · [Run the model](lights_out.py) · [Hardware controller](durable_tag.sv) · [Checks](MAP.md)

**The receiver saved the result. Then both ends went dark before its reply got through. Should the sender try again?**

[No Tables](../no-tables/README.md#the-power-cut-challenge) gave a detector a fixed source number and an alternating bit. This experiment lets the sender repeat its last committed result after a restart. The receiver can recognize the retry and answer it without accepting the same result twice.

[![The stored receipt goes from 110 to 111 on a repeated M and then to 101 on a change to E. Just one bit changes on each live update.](one-change.svg)](lights-out.md#a-one-change-code)

## Lose the acknowledgment

Save [Lights-Out.html](Lights-Out.html) using **Download raw file** on GitHub. Open the file in your browser. All controls work offline and operate only on the simulation.

1. Leave **Both** selected. Each stamp already says **9 · 1 · M**. Choose **Cut & reboot**.
2. Select **Restore & settle**. The sender repeats its record. The independent observer counts one acceptance and one duplicate offer.
3. Select **Submit M**, then settle again. The new record says **9 · 0 · M**.
4. Choose **Interrupt a write**. Try a cut leaving **00**. Start the same preset again and try **FF**. Which turn survived?

The first number is wired into the design. Each side uses three independently programmed byte locations for three logical bits, including an initial blank state. Once a record exists, either possible next verdict changes just one logical bit. The [argument](lights-out.md) explains the encoding and the storage assumptions.

## Play without a browser

Download [lights_out.py](lights_out.py) alone. Python 3.10+ and its standard library are sufficient.

```sh
python -B lights_out.py demo
python -B lights_out.py check
python -B lights_out.py tick tick M tick tick tick tick tick tick tick both tick tick tick tick
```

The last line cuts power immediately before the reply. The word `tick` advances a controller step. Offer a verdict with `M` or `E`. Reset with `sender`, `receiver` or `both`. When a losing endpoint is programming a byte, append its survivor in hexadecimal, for example `both:00`. [More replay details](MAP.md#checks)

The model assumes independent persistent writes and an ordered channel with one outstanding result. It guarantees recovery after a **sender commit**, given eventual successful progress and continued storage integrity. A measurement can disappear before that commit. The receiver’s durable acceptance also says nothing about a separate physical action downstream.

## The interrupted measurement challenge

**A peach for the next reader.** 🍑 What if the power fails while the detector is still working? In particular, what must it remember between the two [Split Ticks](../split-ticks/README.md) readings?

Try alternating two banks. Let one keep the last usable state while the other prepares the next. Interrupt every write, including the one that selects the new bank. Count storage and write operations. Can the recovered detector tell whether a late second reading belongs to its original pulse? What if that reading was never captured?

[**The Handoff**](../the-handoff/README.md) explores two alternating banks. Read the [endpoint argument](../the-handoff/handoff.md) or [try protecting the second tick](../the-handoff/README.md#the-hold-up-challenge).

[No Tables](../no-tables/README.md) · [Graphene Forge](../README.md)

*Hearthline Engineering for Christopher D. Pang · 26 December 2026. All examples are synthetic.*
