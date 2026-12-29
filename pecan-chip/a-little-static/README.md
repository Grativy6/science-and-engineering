# A Little Static

[**Open the noise bench**](A-Little-Static.html) · [Same bit](A-Little-Static.html#same) · [Proof and assumptions](argument.md) · [Source kit](A-Little-Static-Source.zip) · [Map](MAP.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to measure when an Ember’s signal could look like the other port. The original sampler remains available in [The Far End](../the-far-end/README.md).

**The original four levels accept every integer error through ±2 counts.** At three counts a real signal can be refused. At six counts an opposite port can look right if the bit is different. If the bits match, it takes fourteen. A count here is one digitizer step. The hardware has no voltage calibration.

## Try three readings

- **Wrong port seen** moves a genuine A1 from 12 to 18. The sensor sees B0. PECAN expected A1, so it releases nothing.
- **Hidden crossing** moves an actual B0 from 20 to 14. PECAN expected A1. It accepts Rowan and overlooks the other wire. The printed name still agrees with the protected sequence.
- **Same bit** moves Elm’s zero from 20 to 6. The sensor reads Birch’s expected A0. The ordinary data bit never changed.

These outcomes differ from an accepted name changing. The existing comparator either forwards the intended byte exactly or forces a refusal. **Sensor noise alone cannot switch the released serial while that protected reference and the decoder are intact.** The [argument](argument.md) explains what can be inferred about a wire.

## Three digital layouts

| Centers in A0, A1, B0, B1 order | Earliest cross-port mix-up | Earliest same-port bit mix-up | Receiver cells | Mapped area |
|---|---:|---:|---:|---:|
| 4, 12, 20, 28 · original | 6 | 6 | 775 | 7,050.51 µm² |
| 3, 11, 20, 28 · Shift A | 7 | 6 | 707 | 7,400.85 µm² |
| 3, 9, 22, 28 · Separate ports | 11 | 4 | 935 | 7,290.74 µm² |

Each reader uses 136 flip-flops and the same final decision tick. The alternative layouts need matching transmitter centers. The digital area excludes drivers, sensor, protected wiring and timing margins. The baseline remains intact. The search assumes two-step windows, both rails reserved and at least one unused code between windows.

## Noise over an entire read

The slider below the circuit uses an illustrative Gaussian model. Independent noise on 165 samples gives a 99% clean-read target of σ at most about 0.624 counts. A single offset held for all samples gives a different value, about 0.971 counts. Neither is a measured device specification.

[Recorded trials and checks](records/README.md) · [Reproduce them](guide.md).

Christopher D. Pang requested this release. [Download the viewer](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/a-little-static/A-Little-Static.html) · [Download the kit](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/a-little-static/A-Little-Static-Source.zip). Open the viewer locally. Neighboring studies require the collection.

In a checkout use `python3 -B replay.py --all` for the source checks and `python3 -B gates.py` for mapped gates. [Requirements](guide.md).

## Unresolved

Which disturbances are common to all five conductors or persist over several ticks? Can a physical transmitter and sensor make four distinct levels settle within the required windows? The earlier contact and reference assumptions still matter.
