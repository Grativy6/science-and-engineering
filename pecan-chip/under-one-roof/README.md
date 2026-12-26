# Under One Roof

[**Download the standalone experiment**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/under-one-roof/Under-One-Roof.html) and open it in a browser. The page works offline. The Python and hardware checks use the neighboring PECAN studies in this repository.

[**Open the offline household**](Under-One-Roof.html) · [Journal design and proof](design.md) · [Chip](pecan_house.sv) · [Map](MAP.md)

**Juniper may use blue. Cinder may use amber. May Juniper use amber?**

No. Both names and both colors appear in the permission table. Only a grant for that exact pair can authorize a blink. The gate also requires the correct enrolled history and a verified request. A shared journal lets four residents use the same two outputs while keeping their permissions separate.

## Try it

1. **Borrow a blink.** Run one turn. Nothing lights and the journal stays at 0x00E0. Turn on Juniper’s request for blue and run again. Blue lights and Cinder still has amber.
2. **Eight at once.** Run until quiet, or restart after every turn. All four residents get amber in turn, then blue. Leaving the requests on cannot buy a ninth blink.
3. **Replace Cinder.** Hand the seat to BA while AB is asking. Both of Cinder’s permissions clear. Grant BA amber, then run one turn. AB’s old request cannot spend it. Turn on BA’s own request. Juniper, Hazel and Pip retain their permissions throughout.
4. **Power cut.** Cinder spends the grant and power fails before the light starts. Juniper’s request is still eligible. Try the old-word alternative and notice that the first grant stays available.

**Grant** and **Retire** are independent panel actions. **Ask** toggles a held request from a simulated AI. Authority is checked when the owner serves it. A request made while permission was absent can therefore be answered after a later grant. **Pause outputs** blocks new starts and allows targeted withdrawal before resuming. **Restart** retains the journal. The test clients keep offering their requests. **New household**, presets and reloading the page open separate demonstrations.

## What fits

The journal holds eight three-state permissions, Cinder’s selected history and the next seat to consider. Sixteen bits are necessary and sufficient for these exact rules across restart. The [width argument](design.md#why-fifteen-bits-fall-short) counts observable differences after the chip wakes up.

This is the mutable journal size. The roster, evidence, independent verifier, panel, supervisor, logic and output switches are additional. The practice identities use synthetic issuers. No live household, actuators or physical device were accessed.

## Replay

The HTML is a single self-contained file. With Python 3.11+ use the [Book of PEACHES setup](../who-asked/README.md#replay) and retain the sibling studies. Run the following from this directory.

~~~sh
python -B household.py
python -B ports.py
python -B verify.py
python -B count.py
python -B rtl.py
~~~

The policy and width checks in household.py and count.py need only the standard library. The digital replay also needs Icarus Verilog, vvp and Yosys. See [results and reproduction](MAP.md#checks).

## Unresolved

[Save My Seat](../save-my-seat/README.md) explores renewal, a request held across grants and a change of module at the same address.

What is the smallest safe renewal mechanism when a person wants to give the same AI a second grant to the same lamp? This study has one grant per enrolled identity and output. Reopening an exhausted position under an old ticket is deliberately unavailable.
