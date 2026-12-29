# All Five

[**Try the last switch**](All-Five.html) · [Invisible split](All-Five.html#same) · [Argument](argument.md) · [Source kit](All-Five-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang asked Hearthline Engineering to test the split on the final mark of [Every Handoff](../every-handoff/README.md) and publish the result.

[Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/all-five/All-Five.html) · [Download the source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/all-five/All-Five-Source.zip). Open the viewer locally. Links to the other studies use the full collection.

**It works if PECAN owns the final switch.** Two isolated source ports reach the switch separately. Only an all-A or all-B setting forwards a byte. A split, gap or overlap produces an internal refusal. The original reader remembers it through the final decision, even when a split leaves every bit unchanged.

## Try it

1. **Make Birch.** Alder supplies wire 4 and Rowan the other four. The old reader gets 01011, the last mark of Birch, and accepts. The new one refuses. The four masks below the timing bar all produce this false name.
2. **Invisible split.** Elm and Birch have identical final marks. Choose **Only Elm**. The reader accepts Birch, who supplied the first 24. Trade just the high wire. The value stays 01011 but the reader refuses the split.
3. **Legal handoffs.** Willow can supply whole marks 7 and 14. Hazel supplies the rest. The reading still belongs to Hazel. The rule applies to each mark individually.
4. Slide the separate timing experiment to **Ready**. Even a fault first sampled on the decision tick suppresses the result.

## What changed

The [new front end](all_five.sv) drives the unmodified [Every Handoff receiver](../every-handoff/receiver.sv). A qualified byte includes the port’s three status bits. A rejected byte is 0x7F, a value outside every allowed slot. The listener needs no new storage or protocol ticks. The emitter, folded name and independent lamp permission circuit are unchanged.

| Digital mapping | Cells | Flip-flops | Cell area |
|---|---:|---:|---:|
| Earlier reader | 521 | 136 | 6,708.93 µm² |
| Switch alone | 32 | 0 | 207.70 µm² |
| Combined reader | 583 | 136 | 6,746.47 µm² |

Mapping the units together lets the optimizer change the surrounding logic, so the areas do not add directly. Two source bytes and ten local enable signals have to reach the switch. The combined module has 28 input bits including clock and run, up from 10. These are module signals. No package pins, analog contacts, routing area, power or clock rate were measured.

## What ran

- 1,048,576 combinations of both data values and all path settings. Only two settings per pair pass the switch.
- 36,970 clocked trials, including all 1,024 settings at each of 33 positions. The two speakers agree on the tested value in that sweep.
- 353 side-by-side histories comparing the blind reader, the protected receiver, a misplaced observer and changes to the rejection byte.
- Independent finite symbolic checks of arbitrary inputs, legal handoffs, repeated faults, and a one-bit change to an already rejected byte. Skipping position 1, 25 or 33 produced a discrepancy in each case.

[Evidence and corrections](records/README.md) · [Replay instructions](guide.md).

In a checkout, run `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for the mapped replay. [Requirements](guide.md).

## Unresolved

A receiver looking only at merged bits cannot prove how they arrived. The hidden-splice control still accepts false Birch. The switch must see the actual stable route at the sampling edge. A pulse wholly between edges can disappear. Reset clears the frame. A uniform selection of the wrong source, independent authentication and proving a physical contact position remain separate problems.
