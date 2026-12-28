# What goes into a routed result

[Results](README.md) · [Explore the wires](On-the-Wire.html) · [Bench record](reports.md)

## A fair comparison

The two readers have different address formats, so each clock comparison stays within a format. The [Both Ends circuit](../both-ends/ends.py) keeps one active arithmetic lane, sixteen routes, the identical 192-byte read-only guide for that format and the same complete sequence of clocked work. All builds keep all external timing constraints, including the diagnostic ports. The limit here is time from the first launch edge to the earliest immediately authorized answer. A withheld answer, an unavailable memory word or a late human decision is a different comparison.

The first rise counts as one. For W private steps and r events per primary period, the number of complete periods is ceil(W/r) + 10. Compact takes 1,708 steps and general takes 1,681. The experiment preserves the timing of the neutral sample, confirmation and last permission check. It does not include model inference.

## From logical cells to physical wires

1. Rebuild the original gate mapping and both buffer repairs. Confirm each buffered Verilog hash against [Photo Finish](../photo-finish/README.md) or [Both Ends](../both-ends/README.md). Insert explicit LOGIC1 and LOGIC0 cells for the already constant priming input and section output.
2. Use the same Nangate45 typical cells, square floorplan policy, 35% initial utilization, 8 µm edge allowance and 0.50 placement density target. Die sides follow mapped area. Place ports on metals 5 and 6. Use the platform power grid on metals 1, 4 and 7. Legalize and check placement. Signal routing can use metals 2 through 10, with clock routing starting at metal 4. The area policy holds utilization constant across designs.
3. Replace synthesis buffer chains whose entire observed fanout ends in clock pins with clock trees. Preserve clock polarities. The [clock check](clocks.py) traces the old drivers. Repair hold timing, then globally route, resize, legalize and update routing. When a global driver still exceeded a load limit, use a stronger cell with the same function and update its routes. Empty constant aliases can be removed only after verifying they have no internal or external terminals. The actual rails and connected tie cells stay in place.
4. Run [OpenROAD detailed routing](https://openroad.readthedocs.io/en/latest/main/openroad/drt/README.html) and check the resulting connectivity. Count detailed-router violations separately from electrical failures. Use [OpenRCX](https://openroad.readthedocs.io/en/latest/main/openroad/rcx/README.html) to extract resistance, ground capacitance and coupling from the routed design. Export a DEF physical layout, SPEF parasitics and Verilog netlist for each draw. Reload the SPEF for timing.
5. For an extracted maximum-load failure, select a stronger drive grade of the same cell family. Return to the last valid global guides, move only as needed for legalization, update the global routes and repeat full detailed routing and extraction. The first results remain available. All designs face the same final checks.

## Clock limits and fresh timing controls

The reader has one, two or four related clock inputs at equal high and low times. The sources have the same nominal phase relationships and 20 ps edge transition as in the earlier race. The new analysis propagates clock delay through physical buffers and wiring. The input and output timing, 5 fF output loads, released reset, and 50 ps setup and hold uncertainty remain in force. The pre-layout wire-load model is removed. Clock generation upstream of the die is still ideal.

For each ordered pair of launch and capture edges, take its positive phase distance g in periods, with g = 1 for equal phases. At test period P, the setup slack s implies a required period of P − s/g. Take the largest required period over every pair. A 100 ns period and 28 ns slack on a half-period path would imply 44 ns. The maximum-frequency figure is the reciprocal of this bound. A negative minimum-path slack cannot be fixed by simply lengthening the clock.

[The timing audit](score.py) checks 4, 16 or 64 ordered pairs per design. On a fresh DEF and SPEF import the 0.5% longer period must meet setup and the 0.5% shorter period must miss it. We also check minimum slack, slew, capacitance and endpoint coverage. The timing engine prints a rounded period in its clock table, so the audit uses the precise SDC period for these independent trials. It compares the predicted worst slack with STA to within 3 ps.

General's four- and eight-edge brackets overlap. A further run uses the same elapsed deadline of 38.343792 µs for those two circuits, giving each the period required for its own number of ticks. The eight-edge circuit has 69.3 ps left while four phases miss by 71.3 ps. This is a comparison of the two specific placed circuits. It does not imply that the ordering would survive a different clock distribution or process corner.

## What the map represents

The viewer reads the routed DEF. Each overview bin counts cell origins and samples wire length across short pieces of each segment. Long wires are apportioned across the bins and the total length is conserved. The clock overlay follows nets marked CLOCK. The critical overlay follows the clock launch and data nets named on the limiting path, including other branches. The 26 µm center window clips the actual metal centerlines. Its display strokes help distinguish layers. The drawing omits via shapes, cell interiors and power rails. It is a visualization of the routes, unsuitable for making masks.

## Unresolved

The [reference library](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/20253ba8421cf2d9e57001da128d8b7e37b40468/flow/platforms/nangate45/README.md) is a non-manufacturable teaching and research technology. The result covers one layout per final design and one typical corner at 1.10 V and 25 °C. It does not cover timing across process and supply variation, full reset integrity, power delivery, clock generators, antenna closure, foundry DRC/LVS, physical security or packaged silicon.

The two-edge critical path ends at the private diagnostic `match_here`. The present layout includes a timed top-level port for it. Keeping that signal physically inside the protected region and measuring again would test how much the reader pays for this observation point.
