# Last Pulse · PECAN

[**Try the bench**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/last-pulse/Last-Pulse.html) · [Circuit and sizing](design.md) · [Tests](reports.md) · [Map](MAP.md)

## Keep the gate independent

**The permission checks in this model need zero backup capacitance.** They depend on the verified origin, an owner decision and a separate protected grant word that survives reset. The word must be retired and verified before the output can start. Losing the receipt cannot create a new request, make an old grant fresh or authorize a model swap.

One shared capacitor supplies the isolated recorder, including its local clock and memory. A decision starts a short write every time. The capacitor is already charged and connected. If the main rail falls, the recorder draws from it automatically. A supervisor disables the gate. The recorder has no return path to the gate.

1. Try **Approved load** and **No reserve**. The simulated lamp starts once and the journal retires the grant. A power cut immediately after capture leaves the reason unprotected.
2. Select **First pass**, then **Swap the model**. D9 stays the same. The approved session changes and the blink is withheld. The recorder can preserve that decision.
3. Select **Power lost before decision**. Even unlimited energy at the recorder cannot recover an event it never sampled.

## Where to stop

For this board-level example, try **100 nF** as a measurement candidate. An assumed 500 µA total load, 60% usable capacitance, 3.0 V precharge and 50 µs budget give a nominal lower bound of 87.72 nF. The reference memory's supply fall rate sets the limit. An 82 nF capacitor clears the voltage floor but falls too quickly in the model. At 1 mA the first passing E12 size is 180 nF. [Inputs and calculations](design.md#the-reserve)

This is a digital circuit simulation and a separate electrical estimate. No hardware was clocked. The recorder uses a private, pre-cleared byte for one provisioned turn. The receipt stores a decision class only. The fixture binds the slot to D9, its grant and session externally. Reusing a log across identities needs protected attribution.

**Recommendation.** Keep the isolated observer optional for the first hardware prototype. Test the chip pin, the trusted local request path and the atomic grant memory first. Measure the recorder rail before trying smaller capacitors. If post-cut attribution is essential, retain the observer and require qualified charge before offering that logging guarantee.

## Replay

Open the downloaded HTML file offline. Extract the [full repository](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) to run the scripts. Run `python3 -B replay.py` from this folder for the recorded checks. [Rebuild and verify the circuits](reports.md)

## Unresolved

The fuse, verified local load, independent owner panel, isolated supply and atomic grant memory are modeled interfaces. Measure the reset aperture, actual current and capacitance under bias, startup and repeated outages. The public ID alone supplies no authentication.
