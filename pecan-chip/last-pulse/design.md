# The gate and its observer

[Start](README.md) · [Evidence](reports.md)

## The authority boundary

A local fixture fixes the chip label to D9 at synthesis and compares it with an independently trusted enrollment input. A second build uses DA. These are eight-bit examples for testing equality. A chip label is easy to repeat. [Who Asked?](../who-asked/design.md) describes the stronger binding between a device, measured model instance and a verified request. Here a protected signal stands for that verification. No user program can assert it inside the assumed interface. No key storage, attestation or physical resistance to copying was implemented.

The [gate](pin_gate.sv) accepts one fresh owner approval after a neutral sample. The trusted request tag must match [Save My Seat’s rule](../save-my-seat/seat_reader.sv) for seat 2, installed module, enrollment epoch, amber lamp and grant number. In the positive control the word is 1401, the tag is 1221, the model session is 31 and the successor word is 1402, all hexadecimal. One trusted writer owns the seat word.

The gate requests an atomic spend and requires durable completion and an exact readback. It then checks the current verified source, pinned chip, session and tag again at the decision. Withdrawal, lost verification or an attachment-change notice removes the live ticket. A transient swap that might otherwise restore the old values must pulse the trusted change input. If authorization is withdrawn after admission the opportunity can be spent without a blink. Loss of main qualification shuts down the output and discards volatile authority. Held approval cannot start a fresh turn on boot. An incomplete spend and a new grant are distinct cases. An uncommitted grant may remain unspent. The durable controller and eligibility for another fresh approval live outside the recorder.

The original control stored the 13-bit tag twice in effect. On an accepted amber operation, the old odd digit 2g−1 becomes 2g, so bits 4 through 1 of the successor recover g. The module and epoch are unchanged, and seat and lamp are fixed. The [reconstruction check](recovery_check.sv) compares the reconstructed tag and predecessor to every request and word for which the existing rule signals spending. The [paired check](pair_check.sv) compares both actual implementations over a reset and ten sampled steps. This shortcut is specific to this rule.

## What the pulse does

[Last Pulse](last_pulse.sv) samples a one-way, three-line event at the decision edge. Exactly one line selects withdrawal, local start or closed without start. A recorder started with no event remains idle. The [writer](witness_spi.sv) serializes 11, 22 or 44 hex to a dedicated empty A cell. The [previous decoder](../../ember-core/why-it-closed/receipt.sv) is used for the observation test only. The seat word is the independent authority record. No SPI pin, stored reason, recording power signal or writer status drives the gate. The recorded start identifies a local strobe. Physical light still needs a sensor, as in [The Witness](../the-witness/README.md).

On a real board an already charged, isolated rail would feed the capture logic, oscillator, writer and memory. Opening the main source makes the reservoir supply current. A voltage monitor can inhibit new work on the main side. [TI describes supervisor-based power warning](https://www.ti.com/document-viewer/lit/html/SSZTAQ7/GUID-CD23080D-D75F-43C5-A90C-6B45DF979F50). There is no interrupt handler that has to run before the save. The test uses a common ideal time base with the recorder clock continuing independently after capture. A physical implementation needs unidirectional isolation, a qualified common sampling edge, a known idle bus, awake memory and a pre-cleared slot. A cut in the sampling aperture has no exact-recovery guarantee.

## The reserve

The board reference is [Infineon FM25V02A, 001-90865 Rev. *I](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fm25v02a-256-kbit-32k-8-serial-spi-f-ram-datasheet-en.pdf). The [write sequence](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fm25v02a-256-kbit-32k-8-serial-spi-f-ram-datasheet-en.pdf#page=8) requires a write enable, then a write opcode, two address bytes and one data byte. The smallest complete write is a byte. Stopping mid-byte cannot be credited with an independently durable bit. This differs from the earlier subset-write abstraction. One byte can store both marks for the same transfer cost.

At 1 MHz, mode 0, the compiled pins transmit 06, deselect, then 02 00 42 and the reason. The 40th rising clock occurs 41.5 µs after capture. Chip select returns high at 42.5 µs. The engineering budget extends to 50 µs. No readback or other transaction needs to finish on this supply. Completion is credited only for a qualified whole frame. The digital cut test also tracks the last data edge separately. A real device must meet all electrical timing and power conditions.

| Quantity | Value used | Basis |
| --- | --- | --- |
| Serial memory | 220 µA maximum at the specified 1 MHz test point, SO open, 2.0–3.6 V supply | [Electrical table, p. 13](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fm25v02a-256-kbit-32k-8-serial-spi-f-ram-datasheet-en.pdf#page=13) |
| Other load | 280 µA for a total envelope of 500 µA | Assumption for the local clock, latch, drivers, control, leakage and margin. Actual peak current is unknown. |
| Falling supply | At least 100 µs/V, equivalent to at most 10 mV/µs | [Power cycle table and slope note, p. 17](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fm25v02a-256-kbit-32k-8-serial-spi-f-ram-datasheet-en.pdf#page=17) |
| Reservoir and floor | 3.0 V after feed losses, 2.2 V minimum during the budget | Design assumptions, including a 0.2 V allowance over the memory minimum |
| Effective capacitance | 60% of the label | Sensitivity assumption. [Murata on DC bias](https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0005) |
| Series path | 0.5 Ω and net current change bounded by 1 mA/µs | Assumptions including source handoff. Abrupt edges may violate these bounds. |

Use the [constant-current discharge relation](https://www.eaton.com/us/en-us/products/electronic-components/topics/supercapacitor-applications-guide.html) with I in µA, C in nF, R in Ω, t in µs and f the usable fraction. The minimum terminal voltage in mV is bounded by 3000 − RI/1000 − It/(fC). The modeled falling rate in mV/µs is bounded by I/(fC) + R times the current slew in mA/µs. For the nominal case these yield 52.10 nF from voltage and 87.72 nF from slew. The latter is 52.63 nF effective. At 100 nF nominal the bounds become 2.583 V and 8.83 mV/µs. The assumed rail can support at most 570 µA under these conditions. This leaves only 70 µA above the proposed budget. The [solver](reserve.py) considers smaller failing choices and load alternatives.

The falling-rate bound must continue to hold throughout power-down. The model assumes smooth handoff and no worse tail after the write. The memory also specifies at least 50 µs/V on the rising rail and 250 µs from crossing its minimum voltage to first access. These are preconditions outside the 50 µs hold interval. Startup, partial recharge and rearming are not simulated. With just 2.5 V of initial charge, the 100 nF candidate misses the voltage floor.

## Unresolved

The 100 nF result is an E12 board-component candidate under explicit assumptions. It is neither a silicon-area estimate nor a measured component guarantee. A cold memory chip, an oscillator that stops with the main chip, excessive slope at a package pin, backfeed or a late capture can invalidate it. Test those before further size optimization. This single-turn bench has no general log allocator or authenticated multi-user receipt format. A reliable association between a log slot, device and owner session is required before interpreting receipts across replacements.
