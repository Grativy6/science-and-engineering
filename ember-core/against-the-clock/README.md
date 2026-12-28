# Against the Clock · PECAN timing

[**Try the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/against-the-clock/Against-the-Clock.html) · [Timing model and limits](design.md) · [Timing reports](reports.md) · [Map](MAP.md)

**The two-edge reader is slightly quicker to its first answer in both modeled formats.** The four-phase reader uses about half the periods. It also gives each private calculation only a quarter period to settle. The result is a close race in elapsed time.

| Format | Clocking | Setup limit | Reply rise | Elapsed periods | First reply near limit |
| --- | --- | ---: | ---: | ---: | ---: |
| Compact | Two edges | 12.16 MHz | 952 | 951 | 78.20 µs |
| Compact | Four phases | 6.09 MHz | 482 | 481 | 79.01 µs |
| General | Two edges | 12.42 MHz | 944 | 943 | 75.90 µs |
| General | Four phases | 6.15 MHz | 478 | 477 | 77.58 µs |

These are pre-layout estimates for specific buffered gate mappings of [Quarter Turn](../quarter-turn/README.md). No chip was fabricated or clocked. The reference is the [OpenROAD Nangate45 research platform](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/20253ba8421cf2d9e57001da128d8b7e37b40468/flow/platforms/nangate45/README.md). We selected its typical 1.10 V, 25 °C library, a statistical wire-load model, ideal clocks and 50 ps uncertainty. Inputs are already available on reset release. The reply includes PECAN's permission check. Model inference and clock startup are outside it.

## Try it

1. Switch between **Compact** and **General** and compare nanoseconds per period with first-reply time. Choose **Pin loads only** to remove the wire estimate. The ranking holds on these examples, but the change in the estimates is larger than the difference between the readers.
2. Select **Four phases** and compare the highlighted window with **Two edges**. Drag the slider until the available time falls short. The 1% controls use nearby rounded frequencies. The engineering reports contain independent reruns on both sides of each limit.
3. Inspect the reset-release example. The first pass had a problem on a short path that a slower clock could leave untouched. The final timing netlists include buffer and delay changes. The original source, gate protocol and 192-byte guide were preserved.

## Engineering decision

For a first physical feasibility study, start with two edges. One primary clock and fewer sequential cells simplify the next timing experiment. The modeled lead is only 0.81 µs compact and 1.68 µs general. It is too small to call the physical winner. The next useful comparison is a common placed-and-routed target with a real clock network, especially on the crate scanner and the compact decoder.

## Replay

Clone this repository or use [the archive](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this directory, Python 3.11 or newer checks the published reports, timing arithmetic and offline viewer.

~~~sh
python3 -B verify_timing.py
~~~

See [reports and tools](reports.md) for the optional cell rebuild. The library, executables and generated netlists are separate from this repository.

## Unresolved

Neither a safe operating frequency nor a measured clock maximum follows from one typical pre-layout model. The library is a non-manufacturable research reference. Layout, extracted wiring, clock skew, process, temperature, supply, reset behavior and laboratory characterization remain open.
