# Anyone Else?

[**Open the toy**](Anyone-Else.html) · [Half each](Anyone-Else.html#relay) · [Fold the name](Anyone-Else.html#fold) · [Trade two lights](Anyone-Else.html#lights) · [Source kit](Anyone-Else-Source.zip)

## Human notes

28 December 2026 · Christopher D. Pang invited Hearthline Engineering to explore the Peachédex, then requested publication of the resulting experiment. It uses two copies of the [same digital controller](one-mask/project.sv) and a [behavioral OTP model](one-mask/otp_model.sv).

[Download the offline viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/anyone-else/Anyone-Else.html) · [Download the source kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/anyone-else/Anyone-Else-Source.zip). The viewer runs offline. Links to sibling files work in the extracted collection.

## Try this first

1. Start with **Blue alone**. Press **Add Amber**. The first printed digit is still 4. Amber sent C. Look at the red light.
2. Try **New names**. A name with exactly 64 lights cannot keep all of them when a different 64-light name joins it. Count the ones. Then try **Twins**.
3. Choose **Half each**. Move the handoff between digits 2 and 3. Watch a name appear that neither chip owns. Find where it disappears.
4. Try **Fold the name**. Switch from two changes to three. In the folded format the first sample is serial three quintillion.
5. Try **Trade two lights**. See why changing the first digit from 4 to 8 escapes the old zero-count test. Move a light, then try the four-bit example.

## Three ways to listen

The desk combines simultaneous digits with a logical AND on four parallel bits. A silent input contributes F. It sees a single 128-bit word. Individual sources are shown to the experimenter. The wire model assumes synchronized samples and isolated copies of the signals. This exercise does not describe the wiring of any manufactured PECAN.

| Evidence | What it tells the reader | Cost and limit |
|---|---|---|
| Return the combined reading to each port | Any disagreement witnesses more than one distinct permitted name in a fixed group | One final shared objection bit requires a feedback path and a local memory. It works with the old tags. |
| Choose new names with 64 lights and seven even address columns | The combined word alone rejects every mixture of simultaneous distinct new names and detects any one exchange of a light for a dark spot | Same 128 positions, same 32 digits, fewer assignable values. The desk must know the format. |
| Keep a listener at each port for all 32 digits | A port which sometimes participates and sometimes stays quiet falsifies the fixed-group assumption | The fixture must know whether the source contributed, including on an all-ones digit. A listener must outlast its speaker. |

The single-name verdict refers to distinct values present in the observation. Two specimens with duplicate rows can be indistinguishable. An objection from a partial frame means hold judgment. It cannot establish how many chips exist. The address check is an error detector, with no claim of authentication.

A smaller family of paired, opposite halves still allows **2⁶³** names. When two sources take turns, exactly one per digit, up to two changes preserve this guarantee. A valid result must belong to one of the speakers. Three changes can print a valid third name. [Derivation and counterexamples](reasoning.md)

## What we built

The [new circuit](reader.sv) samples the existing high-first output on boot edges 145 through 176. There is no additional readout tick in this logical schedule. The disagreement and participation checks settle after that final edge. We used the original RTL, both saved routed controller netlists and a separate mapped listener. There is no new physical timing claim. The folded-format check runs in the desk software, alongside a separate symbolic test.

One local witness mapped to 17 SKY130 HD standard cells, including 3 flip-flops, with 145.14 µm² of unplaced cell area. The whole two-port fixture with the streaming name check mapped to 149 cells including 28 flip-flops and 1,272.47 µm². These costs belong to the external observation fixture. No changes to the OTP row or to the actual PECAN layout were needed to run it.

[Map](MAP.md) · [Replay guide](guide.md) · [Measured traces and limits](records/README.md)

## Unresolved

The frame assumes a shared clock, exact levels, trusted port presence and a listener that survives withdrawal. If only the combined word survives, what is the largest usable family of 128-bit names in which even three changes cannot produce a third name? The two-change argument here does not settle that question.
