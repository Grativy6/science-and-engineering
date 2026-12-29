# Room for Ember · evidence

[Experiment](../README.md) · [Map](MAP.md)

## Human notes

28 December 2026 · Hearthline Engineering for Christopher D. Pang. The [design](../README.md), gate replays and geometry are preserved here. The layout reuses [One Tile’s technology and measurement methods](../../tiny-tapeout/records/README.md). [Credits and licenses](../../tiny-tapeout/NOTICE.md).

## What ran

[Fresh replay](cold.txt) checks 74,926 cycles in 1,785 cases, with 10,096 full-byte expectations. Other cycles include lamp or masked checks. Source, mapped cells and two routed functional netlists have the same sampled output bytes. Both UIO output vectors must stay zero. [Pin suite](../test/tile_tb.sv) covers the two allowed route tags in the first slot, every alternate value in every enrollment field, all 256 helper bytes with quiet and active cues, owner withdrawal, replacement, malformed lengths, early and repeated decisions, both grant slots, 128 paused mismatches with retry through B, reset and disable. During development a test accidentally expected the first decision to be a repeat. The initial request now serves as a positive control.

[Viewer cases](story.txt) separately sample 78,540 cycles for source and the matched routed layout. The 1,020 schedules combine five request conditions, four drafts and 50 single-edge owner withdrawals plus the continuously held case. Each has 23 setup edges, 50 displayed edges and four readouts. [Viewer verification](../page.py) checks the response masks, the archived digest and that each helper swap preserves all displayed samples other than draft readback. The shown amber signal is a logic level, with no photodiode model. No claim about independence of every possible shared bus implementation follows.

## Veto and proof scope

- [Unrestricted two-step test](proof/veto/monitor.sv.gz) inserts observation-only assertions. For arbitrary initial circuit state and sampled inputs, a hard stop, replacement, existing halt, or a lost hold on a live turn outside valid rearm blocks take, lamp and acceptance. One step later, if running, the controller is in HALT. HALT satisfies the same rule. Separate implications restrict take and receipt acceptance. A completed first pair may explicitly rearm with approval low. Reset and disable end the session.
- [Scheduled test](../authority.sv) checks a 31-step reset, four field writes, a fixed nonzero 16-byte challenge, arm and decision. The four enrollment bytes, cue, early hold, seven hold/withdrawal/replacement samples and draft bytes are symbolic. The output is checked even with approval restored. The seven-sample window includes both prospective drive ticks. Combinational inhibition means an early withdrawal can also shorten a previously high sample. The direct pin trials check both drive edges individually.
- [Results](formal.txt) include an allowed trace, a refusal and a last-edge hold loss. In a temporary copy we removed the live approval requirement. The assertion then failed as intended. Only the unmodified circuit was laid out. The [separate veto proof](veto.txt) and the scheduled assertion are digital checks with asynchronous resets translated for sampled SAT. These checks cannot establish analog pulse capture or all transaction histories.

## Physical evidence

The original [SKY130 tools and assets](../../tiny-tapeout/records/MAP.md) were reused, including the official TT 1×1 DEF, sky130_fd_sc_hd typical 1.80 V, 25 °C library and 20 ns port constraints. The initial deck stopped on a ground alias with no terminals. The existing guarded cleanup removes that empty name from an in-memory build only. The next run reached zero router findings without changing original placement settings. The other trial used a one-site left padding, routability-driven placement, additional hold margin and antenna repair margin. Mapped cells and continuous assignment sets agree, with assignment ordering differences. The arithmetic reports actual placed footprint excluding filler, including taps and buffers. The 60% target is a placement comparison.

[Matched export](matched-export.log) and [spaced export](export.log) used the same DEF-to-GDS conversion as One Tile, including exact 1 nm units and extension of metal inside the already connected pin rectangles. Selected Tiny Tapeout geometry checks and all 43 signal locations passed. The static checks use extracted database wires before stream export. The reloaded SPEF and database agree with the original reported setup and hold slack. No final router markers, antenna findings or reported slew/capacitance violations. Both supplies report connected.

## Unresolved

See [limits](../README.md#unresolved). OpenROAD still skips some LEF58 enclosure clauses without CUTCLASS. Dummy clocks and unused tie outputs have unannotated drivers. No independent DRC or LVS, official full flow, timing across corners, device identity attestation, retained state or fabrication.
