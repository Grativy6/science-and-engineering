# No Catalog · PECAN × Ember Core

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/no-catalog/No-Catalog.html) · [Why it works](argument.md) · [Recorded results](results.json) · [Map](MAP.md)

**Four bytes** preserve every approved answer, refusal, public stock movement and private owner reading in both earlier lab families. For arbitrary compatible sets of counts and capacities, **33 bits are necessary and sufficient** under the contract below. Neither reader stores a lookup catalog.

| Format | Retained bits | Shared catalog | Scope |
| --- | ---: | ---: | --- |
| [Earlier index](../every-safe-answer/README.md) | 24 | 1,145,612 B | Two earlier lab families and their translations |
| [Arithmetic, lab](corpus.hpp) | 32 | 0 | Those same two families, with a verified restriction |
| [Arithmetic, general](reader.hpp) | 33 | 0 | Arbitrary valid inventory sets for the seven questions |
| [Earlier direct form](../every-safe-answer/design.md) | 56 | 0 | Arbitrary valid inventory sets |

The two formats are **separate builds**. They cannot interpret each other’s numbers. The counts above cover one durable record, assuming the firmware version and format are fixed outside it. A 33-bit record takes five bytes in ordinary byte-addressed storage. Startup firmware, disposable working registers, controller logic, permission state, and actual protection or atomicity overhead are separate costs.

## Play

1. In **Three trays**, add two peaches, then **Cut power & restore**. The number changes by two. The packing report becomes ambiguous, but the tray count is still three. The browser drops its working rules and reconstructs them from the number.
2. Choose **Twin A** and **Twin B**. They agree at the start. Add one in each experiment. The packing answers now differ. Preserving only today’s answers would lose that distinction.
3. Choose **Extra bit**. The four-byte specialization rejects that prior. The general reader holds the spare count at first, then releases zero after a single addition. **Tray window** in general mode gives an example with the 33rd bit set.

Only the owner gets this inspector. The original possible inventories are a separate test oracle and are never passed to the decoder. A recipient receives only the requested result or a refusal after authorization.

## Standalone arithmetic reader

From this folder under Linux or WSL, use a C++17 compiler. The first line of an enrollment input is the true stock and capacity. Each subsequent line is a compatible pair. The list must come from a trusted and complete prior. For this example the previous reader had already said two per tray and nine trays.

~~~sh
tmp=$(mktemp -d)
g++ -std=c++17 -O3 -fno-jump-tables owner.cpp -o "$tmp/owner"
printf '17 2\n17 2\n18 2\n' | "$tmp/owner" 32 --log +1 power -1
"$tmp/owner" 32 19801873 +1 power -1
"$tmp/owner" 33 825350374 +1 power
~~~

The command line is for a private mathematical replay. It previews all seven authorized results. In order they are capacity, packing, trays, spare places, crates, mass and dispatch. The code 65535 means held. For pairs, divide by 256 to recover the first quantity and take the remainder for the second. In the clocked version the owner and policy are independent inputs. A blank, missing or stale word is never permission for a new audience.

The decoder counts arithmetic descriptions from scratch. There is no file of offsets, compressed list of histories or stored answer strings. The checkers separately use the earlier lab generators to compare outcomes in bulk. The [clocked gate](gate.sv) receives working arithmetic fields from the firmware after a trusted load. Neither the C++ runtime nor the browser timer predicts the speed of a fabricated chip.

## Reproduce the checks

Clone the [repository](https://github.com/Grativy6/science-and-engineering) or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this directory under Linux run the following commands. The full checks use Python 3.11 or newer and g++ with C++17 support. Add make and Verilator 5.020 for the second command. Allow several minutes. Timing samples vary by host and are excluded from the comparison.

~~~sh
python3 -B verify_no_catalog.py
python3 -B verify_no_catalog.py --clock
~~~

The verifier builds an independent set of test inputs from the earlier labs. The reader itself uses no external catalog, earlier history files or answer strings.

## Unresolved

For the two original lab families, the previous lower bound is 24 bits. The four-byte construction leaves an eight-bit gap. For the broader contract the bit count is settled by the argument and construction. Faster cold startup with the same bound and actual silicon costs remain open.
