# Six tiles for the station

[One Tile](README.md) · [Explore the geometry](One-Tile.html) · [GDS](layouts/3x2/tt_um_pecan_station.gds) · [LEF](layouts/3x2/tt_um_pecan_station.lef) · [Tests](records/stationcheck/report.json)

28 December 2026 · Hearthline Engineering for Christopher D. Pang. This is the wider local experiment. The portable ZIP covers only the one-tile design.

The [assembly](records/eco3/project.sv.gz) joins the resident demonstrator and its last local stop, two lamp observation ports and the replacement-aware receipt checker. It can emit two 137-bit statements and check a returned pair. The host supplies the two identities after verification, the challenge, permissions, store responses and sensor samples. The resident exercises a tiny synthetic example. There are no learned weights.

| Before layout | Flip-flops | Cells | Cell area |
|---|---:|---:|---:|
| Wide assembly | 548 | 2,637 | 28,242.09 µm² |
| With pin harness | 972 | 4,539 | 43,482.95 µm² |
| Increase | 424 | 1,902 | 15,240.87 µm² |

## The price of being able to watch

There are 430 input bits and 491 output bits, including test signals. The [harness](records/eco3/project.sv.gz) holds the inputs in byte registers and selects a byte of outputs. Read the [bit offsets and widths](records/registers.json) from least significant bit zero. A write uses ui = 0…53 and the eight UIO inputs. A read uses ui = 128…189 and returns the selected byte on uo. Keep ena high. Reset low clears the driven word on a bus edge. Write stable payloads first, then issue explicit event edges. Reads do not advance the internal event clocks. The harness offers great visibility at the price of real gates and unrestricted test control.

**One control worth trying** is the [pair of cases](records/stationcheck/cases.json) called `1/one` and `1/other`. Both complete in 1,147 bus cycles. Only the first report pair matches the intended observation. The [fixture](records/stationcheck/bench.sv) checks the vote, request, drive, both observation packets when available and returned records. Across 12 schedules there are 13,701 cycles and 504 sampled output bytes. Specified bits match the earlier examples, and the full sampled bytes agree across source, mapped and routed builds. The fixture preloads verification results. This test cannot verify the signatures itself or measure the real duration of a flash.

## Physical limits

The 3×2 outline is 508.76 × 225.76 µm. It required revised timing constraints, extra buffering, hold repair and a final antenna diode repair. After routing, 6,964 cells including taps occupy 54,857.61 µm². The [final run](records/eco3/route.log) and [fresh timing import](records/eco3/readback.log) agree at the typical corner.

We constrained the bus to 100 ns and eight register-driven clocks to idealized 200 ns periods. Those pulses depend on the order of control writes. Real pulse shape, skew, reset release and crossings still require engineering. The output margins under these constraints cannot establish that arbitrary writes are safe or that this circuit runs at the small project's clock speed.

## Unresolved

A stronger next layout would give the resident one bus clock and explicit event enables, expose fewer test signals and retain both independently observable lamp packets. Use the saved tests as a baseline. An actual shutter, key holder and durable grant store remain separate work.
