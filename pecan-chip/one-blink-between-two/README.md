# One Blink Between Two

[**Download the standalone experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/one-blink-between-two/One-Blink-Between-Two.html) and open the saved file in a browser. The race runs offline. The Python and hardware checks use neighboring studies in the checkout.

[**Race the two Cinders**](One-Blink-Between-Two.html) · [Inside the chip](design.md) · [Controller](one_journal.sv) · [Chip boundary](pecan_owner.sv) · [Map](MAP.md)

**Can only one Cinder spend the blink?** Yes, if the lamp has one trusted owner. Both Cinders can ask. That owner must record the spend before it can start the lamp. Giving both a private copy of a ready journal loses the guarantee.

The two lesson histories AB and BA from [Still Cinder?](../still-cinder/README.md) have precisely the same weights and answers. The signed records are different. In the reference example AB is selected and only AB has permission. Even a program which knows all the weights would still need a trusted observation of which history loaded them.

## Try four races

1. **Different histories.** Change the current history from AB to BA. Watch the start switch sides. The weights never change.
2. **Same request twice.** Both inputs now carry exactly the same approved AB record. The fixed tie rule chooses the left input. Repeat both after restart. The earlier grant cannot buy a second start.
3. **Copy the journal.** Give each side an independent copy of the same ready record. Both accept. Two simultaneous starts can overlap electrically. The separate circuit test staggered them and saw two distinct rising edges on a single ideal load.
4. **Cut before light.** Restart. Nobody blinks. Change the cut to **After the light**. Compare the surviving bytes. They agree even though only one history lit the lamp.

For the two-bank design choose a cut during selector programming. A surviving 00 selects B and spends the grant. A surviving 2A selects A and leaves the original grant ready. Try the same bytes during the spare-bank write. The selector still points at A. The loaded state survives even if the spare byte accidentally looks like a valid grant for somebody else.

The page starts from an already granted AB or BA. Each setting creates a fresh trial, so the user can compare outcomes. The retry button keeps the surviving memory. The counts are test observations. The journal cannot infer the number of observed flashes from a spent mark.

## The cost

| What must fit | In this fixed experiment |
| --- | ---: |
| Possible selected histories | 9 |
| Grant states per history | 3 |
| Logical records | 27 |
| Information required | 5 bits |
| Atomic option | One 16-bit word |
| Arbitrary interrupted-byte option | Three independently writable bytes |
| Temporary flip-flops in either synthesized controller | 19 |

The five bits encode which record is current and whether the grant is empty, ready or spent. They depend on a **fixed, independently trusted roster**. The signatures, signing keys, model measurements, verifier, panel, storage circuits and actual lamp are outside that count. A general growing family of models needs more than these nine positions.

## Reproduce

The viewer is self-contained. For the checks, keep the sibling [Still Cinder?](../still-cinder/README.md#run-it), Who Asked? and The Witness folders. Use Python 3.11+ and the Book of PEACHES setup from the previous experiment. From this folder run the following.

~~~sh
python -B journal.py
python -B verify.py
python -B rtl.py
~~~

The last command also requires Icarus Verilog, vvp and Yosys. It runs the full-ID and protected-slot versions under each memory contract. [Expected checks and synthesis counts](MAP.md#checks)

## Unresolved

[Under One Roof](../under-one-roof/README.md) extends the owner to four household roles, with separate decisions for two lamps and a persistent turn order.

A real implementation still needs a qualified, private nonvolatile memory path and independent reset supervisor. The chip cannot guarantee a blink for every grant across arbitrary outages. Nor can it settle two independent stores that are both allowed to spend the same grant. The results are for simulated hardware.
