# On the Wire · checking the race

[Start](README.md) · [Method](method.md) · [Results](results.json) · [Map](MAP.md)

## Read the evidence

Use Python 3.11 or later from this directory in the extracted [complete repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run `python3 -B verify.py`. This reads [measurements.zip](measurements.zip) in memory. The verifier checks file identities, recalculates the timing limits and repair history, checks the recorded functional and wiring counts and compares the whole offline page against its sources.

The archive contains 236 entries. Each layout directory includes the placement, clock, routing and extraction logs, constraints, two independent timing trials, summaries of logic and wire geometry and a manifest. The manifests also identify files left out of the release, including the large DEF, SPEF, Verilog and optimizer databases. The six final map layers come from the corresponding routed geometry. Pin checks and gate replay counts are recorded results. Repeating them from gates requires a physical build.

| Reader | First draw | Accepted layout |
| --- | --- | --- |
| Compact ×2 | Two electrical misses | `repaired/32x2` |
| Compact ×4 | Three misses | `repaired/32x4` |
| Compact ×8 | Five misses, then one twice | `revision-3/32x8` |
| General ×2 | Clean | `layouts/33x2` |
| General ×4 | Clean | `layouts/33x4` |
| General ×8 | One miss | `repaired/33x8` |

Start at `layouts/<tag>/extract.log` for a first draw. Compare `slow.log` and `fast.log` at the accepted location. Follow the two `deadlines/<tag>/compare.log` files for the close second-place race. `connectivity/` contains the functional comparison summaries.

## Optional physical build

Use a Linux machine with several GiB of scratch per layout, ample RAM and a fresh directory without spaces. Follow the [logic tool versions](../against-the-clock/reports.md) for Yosys, ABC and C++. Supply OpenROAD on PATH or set OPENROAD to its path. [Upstream identities](sources.json) list the original binary, cell library and platform files. Obtain the library at the library URL and the individual tech files at their recorded URLs under their recorded names. Check upstream licensing. No tool binaries or libraries ship here.

~~~sh
python3 -B rebuild.py 33 2 /path/to/cells.lib /path/to/tech --prepare-only
python3 -B rebuild.py 33 2 /path/to/cells.lib /path/to/tech --threads 4
~~~

The first command checks the inputs. The second attempts a fresh placement, routing, extraction, logic replay and comparison. It preserves scratch for inspection. Select 32 or 33 and 2, 4 or 8. Use `--initial` for a first draw. The original experiments used different CPU affinities and parallelism. Internal names, timing and repair targets can change on a new build. The replay deliberately stops on a different mapping or missing repair target. The published checks use the saved runs, with no expectation of deterministic parallel routing.

## Unresolved

These numbers describe one research flow and corner. See [measurement limits](method.md#unresolved).
