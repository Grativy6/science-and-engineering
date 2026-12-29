# The Far End

[**Try the crossing**](The-Far-End.html) · [A silent swap](The-Far-End.html#quiet) · [Proof and limits](argument.md) · [Source kit](The-Far-End-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Christopher D. Pang asked Hearthline Engineering to test the far end of the link after [All Five](../all-five/README.md) and publish the result.

[Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-far-end/The-Far-End.html) · [Download the source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/the-far-end/The-Far-End-Source.zip). Open the viewer locally. Links to the other studies use the full collection.

**Put the comparison at the exact point the reader samples.** A protected copy of the launch catches a change in value. To notice a substitution that preserves the value, the destination needs another observation. This bench tries both a pattern over time and a distinction on the wire itself.

## Try the cases in order

| Same five data wires | All Five alone | Byte comparison | Comparison + pilots | Four levels |
|---|---|---|---|---|
| Rowan and Alder make false Birch | Accepts Birch | Refuses | Refuses | Refuses |
| Equal bit from Elm for mark 25 only | Accepts Birch | Accepts Birch | Accepts Birch | Refuses |
| Same crossing stays through ready | Accepts Birch | Accepts Birch | Refuses | Refuses |
| Equal bit changes source only at ready | Accepts Birch | Accepts Birch | Accepts Birch | Refuses |
| Exact copy of every observation | Accepts Birch | Accepts Birch | Accepts Birch | Accepts Birch |

“Accepts Birch” in the equal-bit examples is the correct name with a missed substitution. The first row is an actual third-name error. The exact-copy case deliberately violates the level error bound. The earlier reader sees a post-switch sample. The new comparators see that same sample and a protected launch reference. None receives the fault mask.

## What the circuits cost

| SKY130 digital module | Cells | Flip-flops | Mapped area |
|---|---:|---:|---:|
| Existing All Five | 583 | 136 | 6,746.47 µm² |
| Reader with byte echo | 615 | 136 | 6,817.79 µm² |
| Reader with echo and pilots | 769 | 142 | 7,158.12 µm² |
| Two-port pilot driver adapter | 45 | 6 | 399.13 µm² |
| Reader with four-level samples | 775 | 136 | 7,050.51 µm² |

The pilot option needs **both** adapter and reader. It replaces the seven quiet wire slots, uses the same data wires and keeps ready at tick 176. Both ends need the new protocol. The four-level option starts with five digitized values, one per data conductor. Its mapping omits the analog drivers, sampling circuitry and calibration. The reference path, package, physical wiring, timing closure, power and manufactured behavior were not measured. The unchanged tick count is a protocol property.

## Evidence

[Source and cell replays](records/README.md) agree on 7,767 trials, each with four listeners. The seven checks distinguish all ten fixed source wires. They caught all 90 ordered wrong-wire exchanges in the modeled sustained test. The level reader caught all 2,046 one-slot equal-value opposite-port crosses in the bounded model. The [argument](argument.md) states which properties extend beyond these runs.

In a checkout, run `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for the mapped replay. [Requirements](guide.md).

## Unresolved

Any unobserved change after the consuming sample can escape these checks. The reference, physical association of ports with Embers and clock alignment remain trusted. Identical observations cannot establish unique physical provenance. No name authorizes the lamp.
