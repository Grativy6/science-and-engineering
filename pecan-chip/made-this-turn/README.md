# Made This Turn

[**Open the timing board**](Made-This-Turn.html) · [Try the limit](Made-This-Turn.html#limit) · [Reasoning](argument.md) · [Source kit](Made-This-Turn-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to test freshness with one software bit after [One Bit In](../one-bit-in/README.md). It continues the separation between proposal, grant and effect in [A0BK](https://zenodo.org/records/22168887).

**A later delivery cannot create a missing local offer.** PECAN samples one choice at a fixed source edge after opening a frozen slot. It seals the result in its own register. At delivery it reads that register and rechecks the local controls. It takes no second software sample.

If an old 1 is already on the line at capture, its age is unknowable from that bit alone. The proposal source must be protected or the design must have a defensible bound on how long every copy persists. The RTL covers the local register and gate. It does not supply a trusted processor implementation.

## Try these three histories

| History with the same owner approval | One Bit In | Made This Turn |
|---|---|---|
| Quiet capture, old 1 at delivery | Spend | Held |
| Fresh 1 at capture and delivery | Spend | Spend |
| Old 1 timed exactly like the fresh offer | Spend | Spend |

**Last veto** cancels both spend pulses while retaining the review. **Delivery lost** shows the other consequence. A valid capture survives a missing later copy. Use the local stop or close the slot to cancel. Dropping the later line is insufficient.

## What it costs

| Earlier resident · same E1 / 31 / 24 image | Earlier listener | Local capture |
|---|---:|---:|
| Software proposal samples per turn | 1 | 1 |
| Boot tag bits | 128 | 128 |
| Meaningful report bits per turn | 2 | 2 |
| Abstract edges per turn | 4 | 6 |
| Flip-flops | 10 | 10 |
| Mapped cells | 71 | 78 |
| Mapped cell area | 630.60 µm² | 660.63 µm² |

No new pins or software-controlled timing channel. The two new phases cost time. The local issuer, exact binding check, owner controls, durable journal, transport and physical actuator are outside these digital cell counts.

[Clocked, gate and symbolic evidence](records/README.md) · [Run the kit](guide.md) · [Earlier model tag](../one-bit-in/README.md).

Christopher D. Pang requested this release. [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/made-this-turn/Made-This-Turn.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/made-this-turn/Made-This-Turn-Source.zip). Open the viewer locally. Neighboring studies require the collection.

In a checkout use `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for mapped gates. [Requirements](guide.md).

## Unresolved

If every earlier high level is gone by tick 5, the next capture at 6 is clear. A copy arriving exactly on tick 6 defeats that schedule. The [waiting rule](argument.md#when-waiting-actually-helps) requires an independently established delay bound. Neither timing nor a permanent tag can prove fresh intent on an arbitrary input. A spend pulse does not prove a lamp lit.
