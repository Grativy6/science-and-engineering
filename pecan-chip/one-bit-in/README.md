# One Bit In

[**Open the handoff**](One-Bit-In.html) · [Why one bit?](argument.md) · [Source kit](One-Bit-In-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Chris Pang brought [A0/Software Boundary-Layer Kernel v0.10.0](https://zenodo.org/records/22168887) back to Engineering and asked how small the hardware/software interface can be while keeping identifiable model tags in silicon. Hearthline Engineering built a digital trial with the synthetic resident from [Room for Ember](../room-for-ember/README.md).

**One writable bit can offer one already-bound request.** A separate serial line reports the model descriptor at boot and two outcomes per turn. The grant, stop, slot validity and resident cue stay independent of the caller. The model tag has no software write port.

## Try the boundary

- **Fresh helper swap** uses the original hardware tag with a newly approved helper. **Old helper grant** keeps the same tag but lacks a matching grant.
- **Old manifest** boots a resident whose last program byte changed from 24 to 21. The old expectation closes the route. **New resident** shows the new table making a different choice.
- **Last veto** leaves review visible and suppresses spend. Approval is separate from a request. A spend signal leaves physical effect unresolved.
- **Fresh pulse** and **Old pulse** in the menu expose the same sample. That one bit cannot establish fresh intent.

The last byte of the read-only 128-bit descriptor is the resident’s actual four-entry program. This is possible because the toy program fits. The [device identity](../two-nametags/README.md) is a separate binding from the model descriptor. A full model and the earlier lamp controller are outside this small test.

## Bench

Both mappings use 71 digital cells and 10 flip-flops. The earlier program maps to 630.60 µm² and the replacement to 633.11 µm² in the reference library. The comparison excludes the slot controller, storage, package, private panel, full model and lamp. No chip was fabricated.

[Clocked records](records/README.md) · [Source checks](guide.md) · [Earlier message boundary](../../ember-core/just-the-messenger/README.md).

Christopher D. Pang requested this release. [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-bit-in/One-Bit-In.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-bit-in/One-Bit-In-Source.zip). Open the viewer locally. Neighboring studies require the collection.

In a checkout use `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for mapped gates. [Requirements](guide.md).

## Unresolved

The grant checker and provenance of the slot live outside this circuit. A trusted controller still has to supply them and keep the grant budget durable. The trial establishes neither a physical blink nor a full A0BK implementation.
