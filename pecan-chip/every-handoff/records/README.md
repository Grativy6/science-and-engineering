# Every Handoff · checks

[Study](../README.md) · [Evidence map](MAP.md)

## Human notes

29 December 2026 · Hearthline Engineering prepared these records for release at Christopher D. Pang’s request.

## Evidence

The [argument](../argument.md) proves the full-catalogue property and the 25-mark minimum for fixed five-bit symbols, given two aligned speakers, one intact mark per sample, no side information and acceptance of every genuine word. It composes across fresh reads. The count H = 2⁶³ + 1 is exact arithmetic over two repeating cases and a ten-mark tail.

The [independent checker](verify.txt) enumerated 33,554,432 choices per pair. Hazel and Willow each account for four accepted schedules. Rowan and Alder each account for one. Every other schedule refused. The four-bit software trial tested every pair of possible bytes and all eight local choices (524,288 cases), then 32,768 byte selections on Hazel and Willow. It did not enumerate 2⁴⁵ orders.

[RTL](updated-rtl.txt) and the [routed sender with a separate mapped reader](updated-ports.txt) agree on 550 startup specimens (170 valid) and 2,164 listening trials. They include resets at every sample through final status, all individual bus-bit flips on a valid trace, clean returns, all positions of a single switch, and a split-wire negative control. Of these, 1,903 refused, 33 were reset and 228 accepted. One acceptance is the intended false Birch outside the intact-mark model. The initial 2,163-trial records predate the added torn sample and revised tight pair. Use the updated logs for the final fixture.

The [symbolic comparisons](formal.txt) cover all stable valid serials on the 178-frame startup harness and all 264 bits of an unconstrained 33-byte reader input over a 35-frame harness. Both comparisons use the same predictor as the device. The 65 basis inputs independently check its linear masks against field interpolation. The deliberately early ready and ignored final mark each gave a discrepancy. [Grant regressions](reg-opt.txt) match 74,926 pin outputs and 78,540 story outputs on RTL and the routed sender.

## Cost

The [same 1×2 digital outline](tall/metrics.json) carries 13,178.89 µm² of digital cells plus a modeled memory area of 9,188.81 µm². Together they occupy 65.30% of nominal placement area, above the 60% planning target. The setup and hold slacks under these assumptions are +7.51 ns and +0.24 ns. A [memory delay sweep](delay.txt) passes 17 ns and misses 18 ns. Actual memory and inter-chip setup and hold are unmeasured. The [separate reader mapping](receiver/size.json) has 521 cells, 136 flip-flops and 6,708.93 µm². Keeping an extra candidate serial uses 63 of those flip-flops.

[Run the replay](../replay.py) · [Kit instructions](../guide.md)

## Unresolved

A genuine wire selector must hold one source across all five lanes, including the repurposed strobe. The reader trusts shared phase and status. The old 32-nibble transport remains an open design constraint. No device, physical memory, lamp, or user model was exercised.
