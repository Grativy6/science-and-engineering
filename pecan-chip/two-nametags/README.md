# Two Nametags

[**Compare the twins**](Two-Nametags.html) · [Count receipts](Two-Nametags.html#receipts) · [Source kit](Two-Nametags-Source.zip) · [Map](MAP.md) · [Evidence](records/README.md)

## Human notes

28 December 2026 · Christopher D. Pang asked Hearthline Engineering to distinguish identical resident circuits with 128-bit labels and compare the cost of naming every event. This digital study builds on [Room for Ember](../room-for-ember/README.md).

[Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/two-nametags/Two-Nametags.html) · [Source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/two-nametags/Two-Nametags-Source.zip). The separate HTML runs offline. Extract the repository for its links, layouts and replay tools.

## Which thing has the name?

A readable 128-bit name fits. Whether it identifies a unique physical item depends on where its value lives.

- **Two different layouts.** The Amber and Blue circuits use identical Room for Ember logic. Their example serials differ only in bit 127. All 32 hex digits can be read again after reset. Manufacturing another copy of Amber repeats Amber’s name. A different constant means another physical implementation.
- **One shared reader.** The same routed controller read two distinct serials from a simulated [ST M24128-U](https://www.st.com/en/memories/m24128-u.html). Its identification page holds a factory-set 128-bit value. Swap the parts and the names travel with the parts. This identifies an assembly if its companion stays paired. The extra memory, bus isolation, pull-ups and receiving fixture are external.
- **The bare die.** To distinguish individual copies made from one mask independently of their package, each die needs a persistent source of difference. We did not implement or qualify a silicon personalization step. These public labels carry no permission and do not authenticate who presented them.

Try **Copy one mask** and **Swap parts**. The first shows why a constant alone cannot number a production run. The second shows why the chip reader has to know what it is identifying.

## Single-tile measurements

Matched runs use [Room for Ember’s](../room-for-ember/README.md) 161 × 111.52 µm outline, 16,493.32 µm² of rows, standard cells, pins, placement settings and 20 ns clock constraint. The 60% planning mark is 9,895.99 µm². Occupied area excludes filler and includes clock cells, buffers and taps. Each row is a complete alternative.

| Design | Occupied µm² | Added µm² | Row use | Room to 60% | Flip-flops |
|---|---:|---:|---:|---:|---:|
| Room for Ember | 9,013.64 | — | 54.65% | 882.35 µm² | 189 |
| [Amber](matched/amber/tt_um_pecan_badge.gds) | 9,190.06 | 176.42 | 55.72% | 705.93 µm² | 189 |
| [Blue](matched/blue/tt_um_pecan_badge.gds) | 9,160.04 | 146.39 | 55.54% | 735.96 µm² | 189 |
| [Companion reader](matched/companion/tt_um_pecan_badge.gds) | 9,539.15 | 525.50 | 57.84% | 356.84 µm² | 203 |

The fixed variants implement a combinational readout, so synthesis can simplify each particular number differently. The common reader streams the 128 bits to the fixture. Both approaches preserve the separate 128-bit challenge. All earlier grant, helper, lamp and receipt samples reproduced on all six routes. See [physical limits and measurements](records/README.md).

## How many numbers?

A 62-bit field has 4,611,686,018,427,387,904 values. A 128-bit field has 340,282,366,920,938,463,463,374,607,431,768,211,456. Our host demonstration reserves the all-zero and all-one labels. The field width describes the number of possible values. Actual uniqueness needs a reliable allocator or enrolled factory serials. The fixture refuses two equal enrollments in its own small list.

Keep the ID at **128 bits**. Put it once per batch with a 64-bit starting ordinal. Each event gets its own position. At one million events per second a 64-bit counter spans about 584,542 years using 365.25-day years. Repeating an ID on every token costs 16 extra bytes per token. Doubling it to 256 doubles that overhead.

The [host example](batch.py) uses six actual simulated turns and a 30-byte header. Header plus events take 66 bytes. An optional 32-byte [SHA-256 digest](https://csrc.nist.gov/pubs/fips/180-4/upd1/final) brings it to 98. A trusted digest helps detect a change to this particular record. It cannot by itself establish the source. The demonstration keeps the next ordinal in host memory and detects an unexpected range. Dropping that memory lets the same first batch pass again. It models neither durable ledger writes nor a signing system.

## Reproduce

From this directory use `python3 -B replay.py` to check the viewer and records. Add `--all` to rerun the six layouts with Icarus and vvp. Use `python3 -B formal.py` separately for the Yosys selector proof and negative control.

Unzip the source kit and run `make test` using Icarus Verilog and vvp. [Pin guide](pins.md) includes the address windows, bus timing, fixed-mask generator and assumptions. The [record map](records/MAP.md) links the gate replay and physical evidence.

## Unresolved

An enrolled part can be moved, an ID can be copied and a fixture can supply unreliable samples. Serial provenance, storage of the next receipt position through a reset, bus timing on a real board, independent layout verification and actual manufacturing remain open. None of these layouts has been submitted.
