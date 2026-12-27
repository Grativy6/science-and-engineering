# Every Safe Answer · Ember Core × PECAN

[**Download the offline lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/every-safe-answer/Every-Safe-Answer.html) · [Argument and layout](design.md) · [Recorded results](results.json) · [Map](MAP.md)

The previous reader needed 16 bytes of protected stock memory. Could it give **exactly** the same replies with fewer bytes, even when the stock changes? Both designs below feed the [earlier permission controller](../the-same-listener/listener.sv). The question names, owner confirmation, stock limits and public refusal are unchanged.

| Protected stock record | Per audience | Common lookup data | Scope |
| --- | ---: | ---: | --- |
| [The Same Listener](../the-same-listener/README.md) | 128 bits | None | Reference |
| [Direct](reader56.sv) | **56 bits** | None | Every valid prior profile, including uncertain histories |
| [Catalog](reader24.sv) | **24 bits** | 1,145,612 bytes | The two enumerated lab families and their approved stock movements |

**For one reader I would start with the seven-byte version.** It cuts 56.25% of the protected record and needs no table. The catalog saves 81.25% per entry but has a substantial shared cost. It is most interesting when protected writable space is scarce or many records can use one read-only catalog. No silicon area, energy or clock rate has been measured.

## Try these cases

- **Three trays.** Add one peach twice. The number of trays remains available when the spare count becomes ambiguous. Both smaller records give the original answers.
- **Twin A and Twin B.** The same seven answers, true stock, capacity and motion limits fit both histories. Add one. One history yields a packing answer, the other a hold. The player compares both at the same position.
- **Same mass.** Several inventories including their empty trays weigh 18,810 grams. A change in stock can destroy that agreement.
- **Missed reply.** The public transcript combines several possible reader states. The catalog has no entry for this shape. The direct reader still preserves every reply.

The page shows private bytes and previews independently authorized questions. It contains just the required catalog entries for these eight cases. The clocked tests generate the full catalog in temporary storage.

## Reproduce the experiment

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). Run from this folder with Python 3.11 or newer. The last command also requires Linux, make, g++ and Verilator 5.020. Allow several minutes for a full replay. All fixtures are synthetic.

~~~sh
python3 -B repack.py ../the-same-listener/old-pair.json
python3 -B repack.py --catalog ../the-same-listener/old-pair.json missed-trays.json
python3 -B verify_answers.py
python3 -B verify_answers.py --clock
~~~

The [owner converter](repack.py) accepts the previous complete synthetic log format. It checks that all possible current inventories fit the catalog before selecting that format. Its private output includes the owner’s inventory. Keep it off the public interface. Compiling a catalog takes longer than direct conversion. For inspection, [catalog.py](catalog.py) can write the ROM files to a new directory passed as its argument. [examples.py](examples.py) and [page.py](page.py) write to fresh filenames. Use the data and template alongside the page to reproduce it.

## Unresolved

The three-byte lower bound covers a specified set of reachable histories with owner restoration. The shortest direct record with no shared catalog remains open. The design assumes a fixed firmware format and protected atomic writes. Real storage may require padding, error correction, version binding or a journal.
