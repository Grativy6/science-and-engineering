# Replay the scans

The [viewer](The-Telltale-Pixel.html) is self-contained and offline. Replays run from this folder next to the unchanged Before the Tap sources. Python checks use assertions. Do not use optimized mode.

## Quick start

Extract the whole source kit or use the repository. Run the following in the telltale-pixel directory. Keep the sibling before-the-tap folder in place.

~~~sh
python3 -B replay.py
~~~

This compares the recorded frames, scan counts, button histories and offline viewer. With the Linux tools below, add `--all` to run the four circuit checks as well. Each step is also available separately.

## Saved frames

With Python 3 and no extra packages, run

```sh
python3 -B study.py
python3 -B rotation.py
python3 -B press.py
python3 -B viewer.py
```

The last command compares the HTML with a fresh generation. The preceding commands check pixel groups, missing samples, all starting positions and the between-read example.

## Fresh circuits

On Linux with Python cryptography, Verilator, a C++ compiler, make, Bash and Icarus Verilog available, run

```sh
python3 -B capture.py
python3 -B rtl.py
python3 -B verify_scan.py
python3 -B verify_edge.py
```

Capture builds the earlier processor in scratch, creates an ephemeral fixture and ends each case without a panel acknowledgment. It verifies the recorded raster bytes. No key interaction is needed. The other three commands build and test the point comparator, scanner and timed six-read observer.

## How much did the conservative rule leave behind?

[press.py](press.py) groups all 186 admissible histories by their six binary answers. They produce 44 different strings. A group tells us the pressed card exactly if all histories in the group agree on that card. Any other group has two possible truths under the very same observation.

[The recorded calculation](records/information.txt) found **46** recoverable histories. The simple hardware comparator accepts 38. Eight more are distinguishable from these readings. For the other 140 no rule seeing only this fixed sequence of six binary values can identify the pressed card with certainty. This is an upper bound on zero-error identification for this schedule and promise. The hardware retains the more conservative rule.
