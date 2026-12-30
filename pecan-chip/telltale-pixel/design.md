# The Telltale Pixel · what a scan can establish

## Six possible cards

[Capture](capture.py) runs the existing Before the Tap processor with the panel acknowledgment withheld. A single synthetic fixture supplies the account, ephemeral public key, nonce and other fixed fields. Cross turns 21, 22 and 4,294,967,295 with two refusal records A and B. The first study had 21A, 22B and Max A. These three [reappeared exactly](records/scans.txt). All six say one review and zero spend. A seventh control changes only the visible port from 41725 to 41726.

A second, hypothetical observer can read an already displayed 192 × 128 panel at a specified address. A sample is the correct binary light state at that instant. Every position belongs to one whole card when sampled. The model allows a card to change between samples. Pixel indices and row numbers start at zero.

## How much can one pixel say?

Two pixels that divide the six cards identically, possibly with inverted polarity, distinguish the same pairs. [Grouping all 24,576 positions](study.py) leaves just three informative divisions.

| What it singles out | Positions | First and last index |
|---|---:|---:|
| Turn 21 | 14 | 9,253 and 10,408 |
| Largest turn | 140 | 9,247 and 10,455 |
| Refusal B | 751 | 13,824 and 16,701 |
| Same on all six | 23,671 | — |

On the original three cards each **known target** could be verified by one chosen position. To identify an unknown original took two fixed positions. The 751 choices unique to 22B all read the refusal. A new 21B agrees with them all.

For six stable cards, one bit from each informative division identifies all six. Each division is essential. Compare 22B with 21B, Max B and 22A in turn. Each neighbor differs in its own division alone. A known 21 or Max target requires only its turn and its refusal. The seventh control agrees with 22B at all six extreme locations, despite [five changed pixels](records/results.txt).

Taking both extreme positions of each division also tolerates a single **known, aligned** erasure of up to 1,155 consecutive samples in ordinary scan order. Each pair still has a survivor. An interval of 1,156 from 9,253 through 10,408 erases every difference between 21A and 22A. Even all the other pixels cannot settle that pair. Six probes are minimal for tolerating even one arbitrary erased probe, since each of the three divisions needs a spare. [receipt.sv](receipt.sv) reports missing evidence separately from disagreement. Missing positions must be identified, with the remaining addresses intact.

## Reading a card that never appeared

Fix a scan order and a target T. For every other possible card X, let F(X) and L(X) be its first and last mismatch times against T. For a switch from A to B after k reads, indices below k come from A. Higher indices, including k, come from B. The entire scan agrees with T exactly when

    L(B) < k ≤ F(A).

The prefix has to finish before the first mismatch of A. The suffix must start after the last mismatch of B. Thus the number of internal boundaries that produce that mistake is max(0, F(A) − L(B)). For every starting position, sum over 6 × 5 × 4 ordered triples of distinct cards. Each triple has 24,575 possible internal boundaries. [The exact counts](rotation.py) use these intervals. A second implementation moved each boundary one sample at a time for rows 0, 55 and 78.

| Starting row | False matches out of 2,949,000 | What happened |
|---:|---:|---|
| 0 | 40,616 | 22A through pixel 11,999 then 21B reads as 22B. |
| 55 | 205,488 | Starting in the gap between fields makes the long way around vulnerable. |
| 78 | 0 | Both ends of the refusal surround the changing turn. |

All 4,032 zero-count starting indices lie in 9,254–10,408 or 13,825–16,701 inclusive. Whole rows 49–54 and 73–86 work. This counts finite possibilities, without a probability model. [Clocked tests](records/scan.txt) exercise 2,450 scans, including all rows, split boundaries, missing samples, late stop and bit errors. The mathematical count covers a larger space than the hardware trials.

**Two switches.** Start at row 78. Show 21B for 9,600 reads, 22A for 12,000 reads and 21B for the remaining 2,976. All pixels match 22B. **One late departure.** Show 22B until the last read and finish with 22A at a shared pixel. This reading is also perfect. The target existed during the second history and was gone by the end.

## What about the instant of a press?

All false third cards disappear for a given target exactly when the mismatch intervals [F(X), L(X)] have a common point. Otherwise a card ending its differences early and one beginning late give the splice above. For a physical button event modeled strictly between readings, the inequalities need separate care.

Suppose the button arrives after b completed reads. A wrong card at that edge must, under at most one change, also fill the entire prefix or the entire suffix. We can rule it out with an exact matching scan if it has a mismatch on **both** sides. For all competing cards this means

    max F(X) < b ≤ min L(X).

The bound is tight. A wrong card can fill a side with no distinguishing sample and switch immediately across the button edge. At row 78 the common sample indices for all targets are 18,853 through 20,008 inclusive. That gives 1,156 sample instants but only **1,155 gaps**, after 18,854 through 20,008 completed reads. [Both adjacent gaps fail](press.py). Row 49 offers 2,877 gaps.

## The small observer

For row 78 take indices 16,701, 9,247, 9,253, then the press, then 10,408, 10,455, 13,824. Each triple alone identifies all six stable cards. A matching reading from both triples implies the right card at the press with at most one change. With two changes, 22B → 22A → 22B can hide 22A on the button step. This assumes a separate sampler with access to the six locations, precise timing and a button at the assigned edge.

**Six is minimal in the worst case for a reader that must accept an unchanged target, with individual noiseless binary pixel reads strictly before or after the press.** For target 22B, each side must distinguish the three neighbors above. Missing one division on either side lets its neighbor fill that side and the press. This also applies to decision rules that choose later pixels from earlier answers, by following the all-match path.

[The compiled observer](edge.sv) requires all six samples and the scheduled press. Each of six targets faces 186 histories, comprising six constant ones plus 6 × 5 ordered changes at six possible boundaries. Of the 186 correct target/history pairs overall, it reports 38 and withholds 148. All 930 wrong pairs are withheld. It deliberately says less than could be inferred from some partial histories. These counts measure a conservative rule. No probability, optimal recall, physical display integrity or human intent follows from them.
