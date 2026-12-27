# Counting the wake-up edges

[Start](README.md) · [Download the timeline](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/first-light/First-Light.html) · [Previous encoding](../no-catalog/argument.md)

## Boundary

The clocked [top level](top.sv) has two separate builds. The width is fixed at 32 or 33. At reset the only per-audience persistent state needed by the arithmetic path is the enrolled number. The trusted environment supplies a stable, bound retained word, reset, clock and live controls. The same arithmetic can be applied to a trusted offer when a predecessor exists. The startup trials measure restoration of an existing nonzero record. The previous enrollment and physical handoff mechanisms are outside that measurement.

Only `visible`, `held` and `word` belong on the recipient side. The retained word, owner pins, request, authorization, power/reset status, internal match, section, armed indicator and completion signals in the fixture are private. In particular the debug match must never leave the protected hardware. It varies by code. External memory reads, reloading a code version and resetting the time base must be independent of the secret.

## Three working parts

1. [The scanner](walk.sv) receives only clock, reset and start. It regenerates the arithmetic intervals in the exact order of the previous encoder. Each interval reports its owner slot count and position stride. Nonempty slots include some reserved positions as before. The scanner cannot branch on the private ID. It visits the whole sequence even after a match.
2. [The selector](resolve.sv) counts forward from code 1, captures the interval containing the word and checks the final total. It divides the within-block offset by the stride to recover an owner ordinal and the position. Seven fixed lane ticks recover the private member. The working fields are reconstructed and latched on the chip. This replaces the previous host-prepared state. The two range totals used as final checks are constants, with no dictionary of block starts.
3. [The existing gate](../no-catalog/gate.sv) stays reset until the working fields are valid. One neutral edge with valid binding, no stop, no request and no confirmation arms the controller. A request is accepted on the following edge. Owner confirmation and seven capacity checks follow. Both permissions and a stop are still sampled at release.

## How the scan is implemented

The scanner first counts simple width intervals. For each multi-capacity mask it reconstructs the shared mass and shared tray descriptions. It then checks periodic spare-place phases. The least common multiple for capacities 1 through 7 uses the required prime powers, computed from the active capacity mask.

For wide and narrow conditions it advances the bounded integer partitions with a lexicographic successor circuit. The 32-bit version also runs [seven arithmetic lanes](envelopes.sv) in two passes. One intersects the stock intervals. The other checks that their extrema actually realize every claimed boundary. The general 33-bit version has room for additional descriptions and omits this pruning. The selector converts the accepted differences into six ramp lengths per boundary on the same basis as the original reader.

For crates the search uses one two-endpoint choice per active capacity. It advances the highest eligible lane first, checks the extreme counts and seeks a feasible common crate count. The narrower reader additionally tests for an earlier tray description and for a common rounded bill. For a common crate count, the extreme gross masses suffice because one more peach outweighs a one-tray difference. This lets the circuit test the two extreme owners. The [earlier rules](../no-catalog/corpus.hpp) provide the independent software comparison.

| Scheduled work | 32-bit ticks | 33-bit ticks |
| --- | ---: | ---: |
| Start edge | 1 | 1 |
| Simple width ranges | 765 | 765 |
| Capacity masks and mass | 30,848 | 30,848 |
| Tray anchors | 424,719 | 424,719 |
| Spare-place periods | 471,161 | 471,161 |
| Wide tray intervals | 2,281,637 | 473,274 |
| Narrow profiles | 1,514,912 | 237,095 |
| Crate search | 11,791,521 | 8,359,319 |
| Final range-count check | 1 | 1 |
| Bit-serial division | 33 | 33 |
| Select owner | 7 | 7 |
| Latch private fields | 1 | 1 |
| Neutral arming edge | 1 | 1 |
| **Ready** | **16,515,607** | **9,997,225** |

Mass and tray visits alternate by capacity mask. Wide and narrow visits alternate by capacity pair. The rows are totals by job. The visits can be interleaved. The player groups those alternating visits.

## The timer and the scope of the claim

Tick zero samples reset asserted. The first edge after reset starts the scan. The done transition occurs at the end of the last scanner edge. One further edge validates the final cursor, then 33 division steps, seven owner lanes and one latch take the reader to decoded. One neutral edge takes it to armed. This is the ready time. With an immediately offered request, the first pulse is another nine ticks later. The tick count is independent of which valid interval matched, given the same reset, public conditions and format. Held controls can delay arming. Faults can prevent it.

The scanner’s inputs contain no code or match wire. Its start comes from the selector’s reset state, left unconditionally on the first edge. No other selector state returns to it without reset. The divider and lane counters never exit early. A mismatch, illegal slot, lost binding or stop during the scan poisons the attempt through the common validation deadline. This reasoning covers the schedule. The testbench compared every arithmetic block and used representative complete boots. It did not individually cold-boot billions of possible words.

The 33-bit reader uses 39.47% fewer ticks here. That does not establish a faster wall clock on physical silicon. Candidate generation includes arithmetic, comparisons and integer division. A real target may require pipelining and extra ticks. The Yosys result is structural. It supplies neither static timing closure nor an energy, area or power-side-channel bound.

## Unresolved

The main cost comes from examining crate combinations. A useful next test is a prefix rejection that skips an impossible branch before enumerating its descendants. It must preserve the exact emitted order and boundary words, with no dependence on the private number.
