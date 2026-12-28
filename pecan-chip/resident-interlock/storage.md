# Before the Blink

[Cut power on the bench](Before-the-Blink.html) · [Writer evidence](reports.md) · [Seven-cell proof](reports.md)

## Three histories with one surviving word

Start with seven cells and person A. Compare a completed blink, a veto just before release and a cut on the edge before release. Each can leave **0001111** in the same private bank. A fresh reader sees the same word all three times. No computation on that word can say which lamp actually began to glow. The recorded start is a test observer outside the authority circuit.

The bank is physically dedicated to D9, its E1 fixture, the enrolled E4 image, session 31, grant G1 and the blink action. These associations are premises of the hardware model. The stored marks distinguish the intended recipient A or B within that scope. They do not identify a chip from a loose piece of memory. A separate observer can read the marks and can never authorize a blink.

## One real clock keeps running

1. Two consecutive quiet observations of an empty bank are required to arm. Any unresolved previous programming, unavailable read or high acknowledgment blocks that sequence. A partial or used slot stays closed on healthy reads.
2. The existing launch, owner condition, private resident decision, card and new press all remain in the circuit. The first seal clock fixes the selected recipient. The reader keeps a protected copy of the open value for this one reservation. Only the existing seal can read that snapshot.
3. Each requested mark gets a one-hot programming pulse when the memory can take it. The controller waits for acknowledgment, then needs two consecutive quiet exact readings of the resulting prefix. If a read is unavailable between those two samples, the pair must start over. Incorrect data close the attempt.
4. The final pair of observations lets the old gate leave SEAL. It then checks the actual physical result again before the registered start. Withdrawal and loss of the display still operate during the waits. A veto can retire the grant in silence.
5. A reset clears all volatile approval and progress. A pending pulse may be lost or may set its cell on the last edge. A genuinely empty bank can be tried again only after the complete new loading, assignment and owner sequence. A surviving mark blocks reuse on normal reads.

The experiment deliberately has no automatic renewal. An acknowledgment that never arrives can leave the controller waiting indefinitely. The owner can still withdraw. Whether one old approval ought to remain live while waiting is a separate design decision.

## Two error contracts

**Isolated read errors.** An observation can differ from the real bank in at most one bit. An erroneous clock must be followed by a clean one. Arbitrary waits, false acknowledgments and lost programming pulses are allowed. A truthful busy signal must exclude writes during a quiet observation. The memory is set-only and has a single writer. For two, three and five cells the sampled proof establishes an exact stored endpoint before a start, the right recipient, a valid preceding owner and resident history, and at most one start over any number of resets. The seven-cell experiment has a separate stronger error model below and also passed the ordinary cut tests.

**Consecutive read errors.** Now every observation can have its own wrong bit. The last write could fail and every read could keep reporting the requested value. Complete physical programming is no longer inferable. The two- and three-cell controllers have histories with two starts. The five-cell controller still prevents duplicates. It cannot always name the recipient of an actual start.

Take the five-cell A target 00111. Suppose the actual last mark is lost, leaving 00110. The controller repeatedly sees 00111 and releases. A later single-bit error can report 00010. An untouched bank with one bad bit can report exactly that value. No observer with this information can distinguish them.

## Seven cells preserve the name

The seven-cell circuit writes three marks belonging to the approved person and then one mark shared by both possible recipients. From the least significant end, bit 0 is shared, bits 1–3 belong to A, and bits 4–6 belong to B. The intended words are **0001111** for A and **1110001** for B.

For a later observation, count the private marks on each side. Name the side with strictly more private marks if its count plus the shared bit is at least two. Otherwise report uncertainty. A reported name requires some earlier approval for that person. Following a start the name must be the actual recipient of that start. Prior to a start it need not indicate the latest attempt or that any output occurred. The observer cannot drive the gate.

The proof uses three properties of the writer and the readout.

- The final comparison sees four desired marks. At least three exist physically. When an unrelated extra mark survives, all four desired marks must exist, since only one bit can be wrong on that read.
- Even if another bit differs on a later observation, the released recipient still has the strict private majority and enough total evidence. Two or more real marks can never appear as an empty bank under one bad bit.
- Before a start, the common mark is requested only after three private marks appear present. At least two of them must already exist. A shared first mark would instead allow a wrong name from one further read error. The controller and observer proof includes interrupted attempts for both people.

**Minimality is specific to this contract.** A fixed clean endpoint must survive one silently missed programmed mark and one different later read error. If a target needs three marks or fewer, at most one may be visible. That observation could arise from an untouched bank. Both targets therefore need four or more marks. Within six cells, each target has at most two positions absent from the other. Losing one private mark and misreading the next on each path can produce the same intersection. No observer can choose correctly in both histories. Seven is the minimum with these set-only cells, fixed endpoint behavior, fallible completion indication and no separate persistent witness. The [enumeration](reports.md) checks all ordered endpoint pairs through seven cells. Only seven has any qualifying pairs.

## Cost of that distinction

| Retained cells | Programming pulses | Press to start | Adapter cells A / B | Whole controller cells A / B | Whole controller area A / B |
|---|---:|---:|---:|---:|---:|
| 2 | 1 | 6 clocks | 140 / 128 | 617 / 636 | 899.346 / 921.956 |
| 3 | 2 | 10 clocks | 160 / 130 | 667 / 634 | 944.034 / 913.976 |
| 5 | 3 | 14 clocks | 141 / 135 | 652 / 625 | 933.926 / 905.198 |
| 7 | 4 | 18 clocks | 182 / 167 | 677 / 662 | 966.378 / 955.738 |

Each adapter mapped to seven volatile flip-flops. Each full reader with a fixed grant interface mapped to 52 volatile flip-flops **including** that adapter. The reader and adapter are optimized together. The earlier 58-flop blink reader accepted an external general journal word, so its count is not an additive starting point. A and B reverse source order. A separate seven-cell owner decoder maps to 16 combinational cells, with no authority connections. The complete five-cell possibility decoder has different outputs and costs 34 cells.

The no-stall timing is two fixed clocks plus four per mark. A delay of two before acceptance and two before completion adds four clocks per mark. These are scheduling counts. Clock frequency still requires a physical timing model. None of the cell counts prices the retention devices, their drivers, the real model, protected buses, power margin, owner controls or physical layout.

## Unresolved

A cleared or substituted bank can give the exact same reader two fresh-looking grants. A sensor or memory endpoint that lies about several bits or pretends to be quiet while retaining a pending write is outside the proven boundary. A protected chip needs to own the bank selection. A trustworthy report of a lamp starting would require a different observation at the lamp itself. A final design also needs a defensible expiration policy for a stalled write.
