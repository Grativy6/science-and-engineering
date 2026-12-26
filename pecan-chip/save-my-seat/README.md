# Save My Seat

[**Download the standalone experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/save-my-seat/Save-My-Seat.html) and open the saved file in your browser. The page runs offline. Keep the neighboring PECAN studies in the checkout to run the code.

[**Open the offline experiment**](Save-My-Seat.html) · [How renewal works](design.md) · [Circuit](seat_reader.sv) · [Map](MAP.md)

River’s household address stays **H1 / seat 2**. Juniper can run on the original module J1 or on spare J2. River can also choose a different AI, Iris. The motherboard carries messages. The reader remembers which module currently occupies each seat, which grant is live and where the owner’s saved place belongs.

## Try it

1. **Yesterday’s message.** Deliver the delayed G1 envelope. The reader keeps G2 ready. Use **Fresh tap** to create a new request, then deliver that message twice. Only the first delivery starts the lamp.
2. **Request held high.** Try pressing again while the old high signal is present. Release, then press. The protected sampler now has an event that occurred after G2 opened.
3. **Swap the chip.** Choose **Spare J2**. Approve the page 7 bookmark and issue G1. Deliver the earlier G1 from J1. Even though the numbers match, the installation has changed from B1 to B2. Return the original module and issue G1 again. Its first request is still stale under B3. Switch to Iris. River keeps the address and Juniper’s notebook stays separate.
4. **Power cut.** Compare the old word surviving with the new word saved before light. Retrying can spend the old, still-ready grant. A saved retirement prevents a duplicate even when it cost the household a blink.

The viewer focuses on River and amber. The underlying reader has four seats and two independent lamps per seat. Each preset starts a clean demonstration. Restart keeps the committed reader word. The timeline and lamp counter belong to the test observer.

## What is remembered

| Place | What stays there |
| --- | --- |
| Motherboard | Delayed, copied or reordered envelopes and a routing hint |
| Personal AI module | Model, device key and a protected request interface |
| Owner’s directory | Stable address, enrollment references and a synthetic notebook bookmark |
| Reader | Current installation, grant numbers, spent state and exclusive output path |
| Human panel | Decisions to pair, remove, restore, grant, renew or withdraw |

The bookmark is deliberately tiny. Seeing page 7 again demonstrates an owner-authorized lookup after a replacement. No transferable personality, private dialogue or full model memory was copied. Matching model bytes alone never count as permission. The three module options per seat are pre-enrolled test configurations. Adding an arbitrary new chip would need an independent enrollment procedure.

## Replay

The HTML works on its own. Use Python 3.11+ with the [Book setup](../who-asked/README.md#replay) and neighboring PECAN studies for the complete replays. Run from this directory.

~~~sh
python -B reader.py
python -B backplane.py
python -B desk.py
python -B verify.py
python -B packing.py
python -B rtl.py
~~~

The first and fifth commands use the standard library only. The digital replay requires Icarus Verilog, vvp and Yosys. All trials use synthetic evidence. The desktop experiment does not open hardware ports, remove an installed model or power off a real system.

## Unresolved

[The Last Word](../the-last-word/README.md) tests replacing the reader itself, including a backup that missed one spend.

The reader refuses to recycle exhausted numbers. A new trusted enrollment procedure would be needed for longer use. Losing every trusted copy of reader state is a different problem from replacing an AI module. [What the simulation assumes](design.md#where-the-guarantee-stops)
