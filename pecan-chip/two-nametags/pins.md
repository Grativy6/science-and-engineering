# Two Nametags · pin contract

Three complete SystemVerilog designs share the same project top name, tt_um_pecan_badge. Compile **one at a time**. Run `make test` with Icarus Verilog 12 and vvp to exercise all three sources. For the underlying grant exercise see [Ember's pin guide](ember.md).

## Fixed layouts · Amber and Blue

Follow the original reset sequence, then keep the owner unpressed, resident cue quiet and enable high. Before starting a turn use ui = 06 and present uio = 80 through 9F in hex. The low four bits of uo give each successive hexadecimal digit, most significant first. Bits 6…4 are 101 on this page. Bit 7 always remains the lamp. Read all 32 digits, retaining leading zeros. These addresses previously aliased low-nibble status reads. All other status addresses retain their meanings.

These two example layouts deliberately differ only in the highest **identity bit**. Placement and routing differ. The numbers are examples, with no claim on an external namespace. To make a new source from an already allocated 32-digit hexadecimal ID, use `python3 -B issue.py 00000000000000010000000000000042 example.sv`. The tool refuses to overwrite files and reserves all zeros and all ones. It changes a parameter in the RTL. Each new constant requires a new physical implementation and area check. Every copy of a particular mask has its value.

## Same layout · attached serial ID

The companion variant uses [ST M24128-U](https://www.st.com/en/memories/m24128-u.html) identification-page behavior. The [datasheet](https://www.st.com/resource/en/datasheet/m24128-u.pdf) describes the identification page, address tables 3–5, section 6.6 and the factory UID. The lab assumes all three address pins low. The memory holds the ID. The reader streams it through a reset-only interface so no ID buffer replaces the full 128-bit challenge. A different physical memory moves the identity.

1. Use an isolated test fixture. Disconnect ordinary payload drivers from UIO 7 and 6 for this mode. The simulated bus resolves low or pulls high. Outside the read, the fixture must isolate the memory from ordinary payload traffic. The switch, pull-ups, ID part and receiver are outside the tile.
2. With enable high, hold rst_n low and ui[7] low for at least one rising clock. Keep ui[0] at the intended enrollment throughout reset. Raise ui[7] while still in reset to select the bus. UIO 7 is SCL, UIO 6 is SDA. Both are open-drain. The lamp output stays low.
3. Supply a suitably slow fixture clock. There are four input ticks per serial clock period. For example, a 100 kHz test clock would give about 25 kHz SCL and 7.32 ms for a 732-tick read. The local 20 ns timing constraint on digital logic does not qualify the EEPROM bus at that speed.
4. The controller sends Start, B0, 00, 00, repeated Start, B1. The peer must acknowledge all four bytes. The controller acknowledges the first 15 returned bytes, ends the 16th with NACK, then issues Stop. At rising clock edges sample uo[0] only when uo[1] is high. Append the bits most significant first. Wait for uo[2] done. Discard failed, incomplete or unregistered reads. Bit 3 indicates a missing acknowledgement. A long clock hold stalls the reader. A fixture needs a timeout and fresh initialization.
5. Lower ui[7] and clock a deselected reset edge. Restore the normal fixture before releasing reset. The Ember permission, helper and receipt pins then behave as before. The ID does not grant a turn.

This is a digital protocol test with an ideal behavioral peer. It omits real bus electrical validation, asynchronous input qualification, full Tiny Tapeout integration and device authentication. None of the example identities is a secret. Assigning serials, keeping an enrollment log and remembering accepted receipt numbers across resets are separate responsibilities.
