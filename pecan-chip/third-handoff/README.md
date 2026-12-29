# The Third Handoff

[**Try eight digits each**](Third-Handoff.html) · [Find the limit](Third-Handoff.html#four) · [Argument](argument.md) · [Source kit](Third-Handoff-Source.zip) · [Map](MAP.md)

## Human notes

28–29 December 2026 · Christopher D. Pang requested the three-handoff extension and its publication. Hearthline Engineering built this digital experiment after [Anyone Else?](../anyone-else/README.md).

[Download the standalone viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/third-handoff/Third-Handoff.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/third-handoff/Third-Handoff-Source.zip). Sibling links in the viewer require the extracted collection.

**Every one of the 9,223,372,036,854,775,808 stored folded serials can stay.** The new transmitter and reader change the second half of the signal. With two sources and one synchronized speaker per whole digit, through three switches a valid result must belong to a contributor. Invalid mixtures are rejected. This does not promise to recover the speakers or detect every change.

## Start with Maple and Ash

Take eight digits from each twice. The earlier readout becomes Birch, serial 3,000,000,000,000,000,001. The new result fails the check. Drag the cut marks. The bars show which positions determine a complete hypothetical serial. At least one side reaches all 63 independent bits through three changes.

**Four changes** selects Cedar and Pine, a different pair. They can produce Maple’s number. **Talk together** selects simultaneous contributions under an isolated logical AND. The new reader can accept a misleading result in that case. The original disagreement listener still needs to be present when overlaps are possible.

## What had to change

The original transport printed the same information twice with its lights inverted. The first eight digits of one serial and the next eight of another could be repeated in the same order. The [counting argument](argument.md) shows that retaining that exact format caps any three-handoff family at no more than 8,589,934,592 names.

The **stored row** still consists of 128 name bits, eight count bits and eight seal bits. It keeps a 63-bit serial, an even-parity bit and their opposite half. The reader at startup checks that exact relation. This is a dedicated profile for the folded family. The earlier arbitrary Amber and Blue names do not pass this profile. There is no automatic choice between formats.

The **signal** still uses 32 digits. The first 16 are unchanged. Each later digit checks nine earlier ones. The matching external receiver collects the first half, tests parity and rotates it to predict each check digit. The reader gets no speaker-selection information. The signal may have a different number of lit bits. Use the matching decoder. A readable public label cannot prove its origin or grant a blink.

## What we measured

- [Rank check](verify.py) and [independent digit checker](verify_digits.cpp) agree on all 9,984 ordered schedules through three changes. The guarantee covers the whole catalogue. It rests on exact projection ranks plus the [argument](argument.md).
- The receiver ran 9,985 frames including the four-change control. For Maple and Ash, exactly three changes produced **450** third names with the earlier fold and **zero** with this one. All 8,990 of their new exactly-three-change frames were rejected.
- The new chip still uses 213 flip-flops. During the first eight data bytes the existing register holds two rotating copies of the upper half. The next eight input bytes are checked against the original complement while the new check bytes enter the register. It clears during readout. Startup ends at tick 176. The full 128-bit challenge register returns to PECAN.
- The modeled 1×2 controller routed with 11,487.27 µm² of digital cells and the unchanged 9,188.81 µm² reserved memory window. That is 60.36% of the original rows, a little over the 60% planning target. At the assumed 5 ns memory delay, setup and hold margins were +7.617 ns and +0.207 ns. The matched 1×1 trials ran out of routing time with unresolved violations. No single-tile fit is claimed.
- The separate receiving circuit mapped to 330 standard cells, including 71 flip-flops, before placement. The two-tile sender cost excludes this receiving desk. The earlier 153,466 sampled grant and veto outputs matched after the new startup on RTL and routed logic.

Run `python3 -B replay.py` with Python 3.11 or newer for the evidence check. Add `--all` with g++, Icarus, vvp, Yosys and berkeley-abc to repeat the gate and symbolic checks. The separate source kit can also run just the Python tests.

[Portable instructions](guide.md) · [Evidence and costs](records/README.md) · [Routed digital layout](tall/layout.def.gz)

## Unresolved

Could a different readout preserve four handoffs at this scale? Can the same output recover the old simultaneous-reply guarantee with no port feedback? The memory block is still a placeholder. Physical retention, mixed-format migration, real wire timing and a complete chip implementation remain open.
