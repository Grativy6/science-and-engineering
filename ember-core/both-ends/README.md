# Both Ends · PECAN

[**Open the offline bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/both-ends/Both-Ends.html) · [How the reader works](design.md) · [Verification and rebuild](reports.md) · [Map](MAP.md)

**Both readers beat 256 primary ticks.** A single arithmetic lane uses four staggered clocks to get eight work edges per period. The same 16 routes, the exact 192-byte guide per format and the original saved words are preserved. The compact reader answers on tick **225** and general on **222**. That includes the initial launch, validation, neutral arming and an immediately approved request.

In the viewer, choose compact and switch from **Old divider** to **Seven slots**. One fewer private step changes 256 into 255. The eighth physical edge is still there to catch a veto.

| Compiled experiment | Compact steps | Compact reply | General steps | General reply |
| --- | ---: | ---: | ---: | ---: |
| [Prior two-edge control](../short-circuit/README.md) | 1,882 | 952 | 1,866 | 944 |
| Eight slots, old arithmetic schedule | 1,882 | 247 | 1,866 | 245 |
| Two slots, new schedule | 1,708 | 865 | 1,681 | 852 |
| Four slots, new schedule | 1,708 | 438 | 1,681 | 432 |
| Seven slots, new walk with old divider | 1,709 | 256 | 1,682 | 252 |
| Seven slots, new walk and divider | 1,708 | **255** | 1,681 | **252** |
| Eight slots, new walk and divider | 1,708 | **225** | 1,681 | **222** |

### How much time did that buy?

| Format | Prior limit | Eight-slot limit | First reply near limit | Mapped cells |
| --- | ---: | ---: | ---: | ---: |
| Compact | 23.885 MHz | 5.763 MHz | 39.82 → 38.87 µs | 445,805 → 600,925 |
| General | 24.282 MHz | 5.993 MHz | 38.83 → 36.88 µs | 229,540 → 346,727 |

Under the same research cell and wire model the estimated savings are **2.4%** and **5.0%**. The guide stayed the same size. The extra clock banks increased the temporary storage. At 6 MHz both eight-slot builds miss setup. These are unplaced timing estimates. No hardware was clocked.

### Try it

The HTML works offline on its own. For a check or a new SystemVerilog export under Ubuntu, run from this folder in the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip).

~~~sh
python3 -B compare_runs.py
python3 -B page.py --check
work=$(mktemp -d)
python3 -B ends.py 32 8 "$work/compact"
python3 -B ends.py 33 8 "$work/general"
~~~

## Unresolved

The gain in microseconds is small enough for physical routing and clock skew to matter. Can the shorter walk beat eight slots on elapsed time with fewer banks? A fair comparison would map the new two- and four-edge arithmetic under the same conditions.
