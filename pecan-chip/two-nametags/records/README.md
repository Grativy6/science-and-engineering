# Two Nametags · measurements and controls

[Notes and limits](../README.md) · [Evidence map](MAP.md)

## Human notes

28 December 2026 · Hearthline Engineering for Christopher D. Pang. [Project](../README.md) · [Earlier platform and credits](../../tiny-tapeout/NOTICE.md). All IDs in this study are public examples.

## Measured layouts

All designs reuse the checked [Room for Ember source](../../room-for-ember/src/project.sv) and [One Tile assets](../../tiny-tapeout/README.md). At the 60% planning mark there were 882.34624 µm² left. Using the pinned [standard cell footprints](../../tiny-tapeout/records/sources.json), 128 dlxtp_1 latches alone would cost 1,921.8432 µm². Ordinary dfxtp_1 flip-flops cost 2,562.4576 µm² for 128. Both would need power. A uniform straight bank using the 7.2 µm length and 2.76 µm pitch in [SKY130 Table 64](https://skywater-pdk.readthedocs.io/en/main/rules/periphery.html) would budget about 2,544 µm² at one pitch per bit, excluding sensing and control. That is a scale estimate for this arrangement, not a minimum for all nonvolatile technologies. We have no qualified per-die programming macro here.

| Matched settings | Cells | Wire | Vias | Setup | Hold |
|---|---:|---:|---:|---:|---:|
| Amber | 1,072 | 20.601 mm | 6,573 | +6.50416 ns | +0.14306 ns |
| Blue | 1,073 | 20.113 mm | 6,538 | +7.50127 ns | +0.18651 ns |
| Companion | 1,108 | 20.748 mm | 6,834 | +7.39553 ns | +0.15274 ns |

Each design also used the padded run as a separate sensitivity check, with occupied areas of 9,226.3488, 9,218.8416 and 9,547.9072 µm² respectively. OpenROAD increased its internal placement density setting for those padded runs. All three matched runs used the previous 0.60 setting. The table uses matched settings only. Final area includes taps and wiring cells and excludes filler. The first tick-indexed serial reader already cost 8,983.616 µm² in unplaced logic versus 8,067.7376 for Ember, a 915.88 µm² increase. Byte, bit and phase counters reduced that to 8,749.6416 before placement.

All six final databases reported connected routing and supplies, empty final detailed-route and antenna reports, positive setup and hold in the database and after extracted SPEF reload, and no reported max-slew or max-capacitance flags. Early global-route antenna repair warnings preceded the final checks. The same KLayout export and selected Tiny Tapeout functions as One Tile checked the 43 pin positions, names, boundary, power pin presence and layers. The export covers the original pin metal inside its contact rectangles. Timing uses the routed database, SKY130 HD typical 25 °C, 1.80 V and 20 ns bus constraints. These numbers do not rate the external serial bus.

## Functional boundary

- [Symbolic comparison](formal.txt) varies all 128 bits and all read inputs in the parameterized selector. The top output bit must pass through. Non-read addresses must pass all bits through. A temporary version that always selects the lower half fails. This proves the selection rule, not the area of every possible label.
- [Read tests](exactread.txt) repeat each 32-digit read and change order after reset. The external peer responds only to the two bus wires using [the ST protocol](https://www.st.com/resource/en/datasheet/m24128-u.pdf). Normal reads take 732 clocks and a delayed sample takes 734. Four missing ACK positions stop without data. The 138 runs include all 128 individual bit changes and two reserved values. A zero or all-one word may still be transmitted by this digital reader. Host enrollment rejects both.
- [Earlier tests](exactcompare.txt) compare every recorded output and both bidirectional output buses over 74,926 pin cycles and 78,540 viewer cycles per build. Three RTL variants and three routed variants per placement pass. The extra read modes have their own fixtures. The previous veto samples cover the old commands. These finite tests do not prove every possible future history.
- [Host exercise](../batch_check.py) takes six earlier traces, packages the same events for two serials, checks header and digest agreement, and rejects duplicate enrollment, label-format errors, unexpected ranges, truncation and counter overflow. Reinitializing the cursor permits an earlier batch again. The host must trust its digest and retain its position. Nothing in this fixture signs, authenticates or stores a ledger inside the tile.

## Unresolved

Full rule decks, layout-versus-schematic verification, timing across corners, actual bus timing, electrical isolation, UID provisioning and permanent identity bound to the bare die remain unverified. The router skipped some LEF58 enclosure clauses without CUTCLASS. No actual silicon, paid service or fabrication submission.
