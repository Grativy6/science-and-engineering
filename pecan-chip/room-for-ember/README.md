# Room for Ember

[**Try the last veto**](Room-for-Ember.html) · [See the layout](Room-for-Ember.html#layout) · [Source kit](Room-for-Ember-Source.zip) · [Map](MAP.md) · [Run records](records/README.md)

[Download the offline viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/room-for-ember/Room-for-Ember.html) · [Download source and tests](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/room-for-ember/Room-for-Ember-Source.zip)

## Human notes

28 December 2026 · Christopher D. Pang asked Hearthline Engineering to add fixed resident and permission gates to [One Tile](../tiny-tapeout/README.md) while retaining the final veto. The digital design and layout study are published here. No silicon was ordered.

**It fits in the local SKY130 flow.** The new design took 54.65% of the same placement rows. The result includes both grant slots, the two lamp reports, all 128 bits of the rotating comparison, an independent draft register and a separate Apply after every full frame.

## Try it

With **Ember asks**, keep permission held and change the helper from 2A to 71. The draft changes while the lamp drive and receipt decisions stay the same. Try **Ember stays quiet** with the helper copying the blink code. The owner’s approval alone cannot supply Ember’s missing request.

On a clean turn, withdraw only at the selected tick and restore approval immediately. Each row describes an actual replay of the routed digital gates. A means the requested lamp and B is the bystander.

| Withdrawal | High drive samples | Saved receipts |
|---|---|---|
| Tick 5, first drive | None | Neither |
| Tick 6, second drive | 5 | Neither |
| Tick 28, Apply A | 5 and 6 | Neither |
| Tick 29, after A | 5 and 6 | A |
| Tick 48, Apply B | 5 and 6 | A |
| Tick 49, after both | 5 and 6 | A and B |

A saved quiet report from B contains zero. Its presence flag is what distinguishes quiet from missing. Once a sample has occurred, withdrawing later cannot erase it. Stopping before the first high can still consume the grant.

## What is baked in

[Still Ember](../still-ember/README.md) supplied device D9, resident E1 and the fixed example session value 31. Here 31 identifies a fixed revision. [Break Before Make](../resident-interlock/README.md) supplied the four-entry image 24. Freezing that image removes the loader from this exercise. The hardware selects an action from the local cue. Only the blink action, the correctly addressed grant and a fresh common owner edge can start the grant controller. Approval must remain high. The helper can change its draft on the same bus, with no permission command hidden in its byte.

The grant names the next slot and one of the two lamps. The original issue and seal steps precede the drive. A drive edge starts the report window. The earlier manual release command and direct host grant command are gone. There is no way to request an action by sending the correct label alone. The [pin protocol](docs/info.md) describes the changed interface, including how to exercise the second slot without resetting its predecessor.

These constants identify a **synthetic circuit design**. They are public and repeat across copies. The demonstration has no learned weights, private chip credential or means of verifying who drives its pins. The panel, local cue and externally verified reports need trusted wiring in a physical implementation.

## What it cost

| 1×1 design | Placed area | Rows used | Flip-flops | Signal wire | Setup / hold slack |
|---|---:|---:|---:|---:|---:|
| One Tile | 7,921.35 µm² | 48.03% | 178 | 13.911 mm | +7.971 / +0.181 ns |
| [With Ember](matched/tt_um_pecan_ember.gds) | 9,013.64 µm² | 54.65% | 189 | 19.499 mm | +7.669 / +0.150 ns |
| [With more spacing](layout/tt_um_pecan_ember.gds) | 9,041.17 µm² | 54.82% | 189 | 21.571 mm | +7.582 / +0.220 ns |

The matched change used 1,092.30 µm² more, including the redesigned interface. About 882.35 µm² remain to the 60% planning target. Both layouts used the original 161 × 111.52 µm outline, 43 signal rectangles, library and 20 ns bus. The spaced run used extra placement padding and repair margin. Both passed the selected route, antenna, power continuity and geometry checks. The slack values are static timing estimates in one typical library corner.

## Reproduce

The standalone viewer works offline. For local links and replays use the extracted repository. Check the saved results with `python3 -B replay.py` and run the compiled tests with `python3 -B replay.py --all`.

Unzip the source kit. Use `make -C test test` with Icarus Verilog and `yosys -s authority.ys` for the scheduled check. The [evidence guide](records/README.md) describes the unrestricted veto check, a deliberately faulty control and the independent saved-build replay.

## Unresolved

A fixed revision cannot distinguish two starts of the same resident. The fixture supplies fresh challenges and the enrollment on reset. Grant marks and reports do not survive power loss. A brief withdrawal between sample edges may leave no record. Full rule checks, layout-versus-schematic verification, reset and input qualification, multi-corner timing and fabrication remain open.
