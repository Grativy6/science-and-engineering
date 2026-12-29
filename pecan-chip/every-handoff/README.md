# Every Handoff

[**Try the last mark**](Every-Handoff.html) · [Switch every time](Every-Handoff.html#all) · [Proof](argument.md) · [Source kit](Every-Handoff-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang asked Hearthline Engineering to generalize [The Fourth Handoff](../fourth-handoff/README.md) to 9,223,372,036,854,775,809 handoffs and publish the result.

[Download the standalone viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/every-handoff/Every-Handoff.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/every-handoff/Every-Handoff-Source.zip). The viewer links to neighboring studies in the full collection.

**All 9,223,372,036,854,775,808 names fit.** In this model the reader can switch after every sample for as many readings as you like. If it accepts a name, one of the two aligned speakers supplied it. It can also refuse every mixed reading. A fresh, complete, valid reading always works.

## Find the third name

Choose Rowan or Alder for the final mark. Both choices refuse. Now select **Split wires**. The high bit comes from Alder and the low four from Rowan. PECAN sees Birch. The demonstration deliberately breaks the requirement that the whole mark come from one speaker.

**Five switches** uses the earlier pair on the shorter link. **Still Hazel** lets Willow supply two marks that agree with Hazel. The reader can name a contributor without establishing sole participation.

## What changed

| Link | Data slots | Total data bits | Guarantee for two speakers |
|---|---:|---:|---|
| [The Fourth Handoff](../fourth-handoff/README.md) | 32 × 4 | 128 | Up to four changes. A fifth can produce Birch. |
| Every Handoff, clocked | 25 × 5 | 125 | Any selection, including switching at all 24 gaps |
| Four-bit option, software | 45 × 4 | 180 | Any selection, including switches inside triples |

The stored fold stays 128 bits. Each aligned sample now carries a five-bit value. **Any 13 determine the name.** Someone supplies at least 13 of the 25. A valid word agreeing with that speaker at those positions must be theirs. [The length argument](argument.md#why-the-last-mark-is-necessary) also rules out a shorter fixed five-bit reading with this many names under the same conditions.

## On the bench

Keep the chip in reset and follow the common scan clock. Read and check the existing folded row first. The twenty-five five-bit marks appear after ticks 144 through 168. Pins 4 through 0 now carry data together. Pin 4 used to be the digit strobe. The next seven ticks must be quiet. Tick 176 must say ready. Failure and lamp keep pins 6 and 7. This requires a coordinated reader update. The serial, eight-bit count and eight seals stay unchanged.

The receiver starts with run low. Raise run to sample the bus for steps 144–176 in order. It holds the result until run is cleared. The caller must establish frame alignment and reset between reads. The sender and receiver tests sample settled outputs. They make no analog timing guarantee between separate devices.

| Digital comparison | Fourth | Every |
|---|---:|---:|
| Sender flip-flops | 213 | 213 |
| Routed digital area | 11,466.00 µm² | 13,178.89 µm² |
| Including the modeled memory window | 60.30% | 65.30% |
| Separate reader flip-flops | 71 | 136 |
| Separate reader cells | 338 | 521 |

The routed sender uses the same 1×2 outline. The companion reader was mapped separately. The 65.30% figure exceeds the old 60% planning mark. The test keeps all 153,466 previous post-startup signal samples. [Evidence, test counts and assumptions](records/README.md) · [Reproduce the tests](guide.md).

In a checkout, run `python3 -B replay.py` for the saved evidence. Add `--all` to replay the arithmetic, sender, receiver, symbolic tests and gate results. [Tool requirements](guide.md).

## Unresolved

The five-bit path needs one choice across all five data wires, synchronized sources and a frame boundary the reader can trust. The 45-mark path lengthens readout. An arbitrary-switch solution for the exact prior 32 × 4 interface remains open. Neither path promises timely delivery or physical authentication. A name carries no authority on its own.
