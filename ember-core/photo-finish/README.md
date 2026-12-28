# Photo Finish · PECAN

[**Replay the race**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/photo-finish/Photo-Finish.html) · [Design and interpretation](design.md) · [Evidence](reports.md) · [Map](MAP.md)

**Two edges give the fastest modeled first reply for both formats.** All three clock arrangements run the same [Both Ends arithmetic](../both-ends/README.md), including the directional search, compressed crate digits and shorter division. Compact uses 1,708 private updates. General uses 1,681. Every version has one lane, 16 routes and the original 192-byte guide per format.

| Reader | Two edges | Four phases | Eight edges | Lead over second |
| --- | ---: | ---: | ---: | ---: |
| Compact · 32 bits | **36.057 µs** | 37.039 µs | 38.867 µs | 0.983 µs |
| General · 33 bits | **35.294 µs** | 36.106 µs | 36.875 µs | 0.813 µs |

Select **Same MHz** to reverse the order. With a shared primary rate slow enough for all three, eight edges win by fitting more steps into each period. When each runs at its individual setup limit, the two-edge design runs its primary clock roughly four times as fast. It also has the fewest mapped cells and flip-flops in each format.

These are pre-layout timing estimates with one typical cell library and ideal clocks. The first answer includes startup, validation, neutral arming and an immediate approved request. The model excludes clock startup, external memory delay and inference. It does not establish a device frequency.

## Replay the experiment

Open the downloaded HTML directly. For the scripts, extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run these checks from the lab directory using Python. The complete rebuild commands are in the [bench record](reports.md).

~~~sh
python3 -B score.py
python3 -B page.py --check
~~~

## Unresolved

Routing or clock skew could change a lead under one microsecond. For an application with a hard 256-primary-tick deadline, only the eight-edge arrangement among these three qualifies.
