# Say No First

[Run the experiment](Say-No-First.html) · [Previous circuit](gap.md) · [Test record](reports.md#say-no-first) · [Bench](Bench.html)

Can PECAN tell when the return wire sticks high? The original panel in Across the Gap sends a continuous high for “the card is still right.” A broken wire held high and a working panel holding permission can give the reader exactly the same evidence for the entire decision.

**Ask for a low even when the answer is yes.** A wire that cannot go low will miss that test. If the line is still high at the decision, refuse the blink immediately. We can find out later whether the wire can follow instructions.

## Watch the last quarter tick

Set **At tick 46**. Compare the same button press in two trials. On the first, the panel detects a bad current pattern at 45.55 and withdraws. On the second the card is fine, but the wire sticks high at 45.55. The reader sees the same evidence through the decision in these direct-link simulations.

| Reader time | Expected use | Working line, real stop | Stuck line, panel agrees |
|---:|---|---|---|
| 45.25 | Check low | Low | Low |
| 45.50 | Check high | High | High |
| 45.75 | Let data settle | High | High |
| 46 | Decide | High, refuse | High, refuse |
| 46.25 | Check low again | Low, no alarm | High, alarm |

A high at 46 is enough to refuse. At 46.25 the first line demonstrates that it can still go low. The second fails the test. If the link clocks stop immediately after 46, both actions remain blocked and neither alarm is set by the end of the run at 59. A receiver can protect the decision before it can explain why it stopped.

## The actual gate

[Two endpoints](pilot_link.sv) surround the [existing panel and reader](pilot_root.py). Each has its own two-bit phase counter. Both start in the final phase with no valid pair. The two diagnostic values are unconditional when powered. In a healthy frame the sender then holds its current answer over the two remaining beats. A mismatch sets the corresponding missing-low or missing-high bit until the run resets. Alongside two phase bits and two alarm bits, one receiver register holds the result of the current pair of tests.

The return permits a check only if the phase is correct, the two tests passed this frame, neither sticky alarm is set and the present data symbol matches. The decision samples the actual value at that edge. The resident identity, approved proposal, human press, local owner veto, three observations and recorded grant still have to pass. A probe alone cannot start the lamp. Changing the helper draft left the tested authorization traces unchanged.

A clean press at 26.5 still votes at 28, writes four positions and starts the lamp at 46. If a stop arrives after those writes, the grant remains consumed. The output stays off. The panel fault and the record of a spent grant have different lifetimes.

## Test both polarities

The first two columns below use a good card with a permanent high arriving from tick 24 through tick 46 inclusive. The other columns use a real stop at 45.55 and a fault arriving between 45 and 46 inclusive. Two recipients, spacing 0.05 tick. Each entry counts runs. Smaller is better in the blink columns.

| Reader | High alarm / 882 | Blink under high / 882 | High masks stop / 42 | Low masks stop / 42 | Middle masks stop / 42 |
|---|---:|---:|---:|---:|---:|
| Original steady high | 0 | 882 | 42 | 0 | — |
| Test both, finish high | 882 | 30 | 30 | 0 | — |
| Test both, finish low | 882 | 0 | 0 | 20 | — |
| Test both, finish in a separate window | 882 | 0 | 0 | 0 | 20 |

In **Stuck high**, drag across 45.25. A high arriving just after that test can still pass a high-permit reader at 46. Its alarm at 46.25 is too late. In **Stuck low**, move past 45.50. A low there can counterfeit the final low. The last ten arrival slots times two recipients give the 20 failures. These counts depend on the chosen arrival times.

This is a limit of a one-bit final sample with arbitrary fault onset. Consider a fixed history up to the last sample that still allows either answer from the panel. The permission code must be one of two levels. If the connection sticks to that same level just as a veto would change it, the reader sees the same input history as a valid approval. More memory of the identical prefix cannot separate the two. A third distinguishable level can reserve both rails for refusal if the fault set contains only those rails. A fault at the new approval level recreates the problem.

## Cost of a real distinction

| Installed digital model | Flip-flops | Mapped cells, two orders | Library area, two orders |
|---|---:|---:|---:|
| Steady | 95 | 1,082 / 1,123 | 1593.872 / 1635.900 |
| High | 102 | 1,132 / 1,172 | 1679.790 / 1705.858 |
| Low | 102 | 1,195 / 1,137 | 1723.946 / 1674.204 |
| Middle symbol | 102 | 1,142 / 1,096 | 1690.696 / 1638.028 |

Seven extra flip-flops buy this check in these builds. Two are in the panel, five in PECAN. The binary versions use one return data conductor, with shared timing and reset assumptions. They need four aligned link beats per reader period, plus sender and receiver circuitry. The external harness keeps the pins distinct. The mapped counts include the existing digital reader and exclude actual clock generation, drivers, wiring, bias, analog references, sensing, retained storage and layout. Library estimates vary with input order. The middle-symbol experiment uses a two-bit digital representation and assumes a physical voltage window that has yet to be designed.

## Unresolved

**Before encoding** gives a working transmitter the wrong input. All probes pass, and all four readers blink despite the panel veto. **Too late** moves the veto to 45.95 with 0.125 tick of modeled propagation delay. None can receive that change by 46. A transient between tests can disappear entirely. A skipped clock beat or an excessive delay can produce the same alarm as a faulty wire. A fault flag means a required value was missing. Its physical cause, analog thresholds and behavior at a real sampling edge remain open. All results are simulated.
