# The five choices

[Open All Five](All-Five.html) · [Run the checks](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering to check the source of each of the five bits through the very last mark. This experiment assumes a synchronized digital receiver with two isolated input ports. Each port carries one stable Ember’s correctly formatted reading.

## The limit of watching data

Rowan, serial 3,000,000,000,000,000,008, matches the first 12 marks of Birch. Alder, serial 3,682,844,677,805,682,113, matches Birch’s next 12. The high wire is on the left.

| Last mark | 4 | 3 | 2 | 1 | 0 |
|---|---:|---:|---:|---:|---:|
| Rowan | 1 | 1 | 0 | 1 | 1 |
| Alder | 0 | 0 | 0 | 1 | 0 |
| Birch | 0 | 1 | 0 | 1 | 1 |

Choose Alder on wire 4 and Rowan on wires 3 and 0. Either source works on wires 2 and 1. All four choices produce the same 25 marks, seven quiet slots and final status as genuine Birch, serial 3,000,000,000,000,000,001. Even a reader that keeps the entire history gets identical observations. If it has to accept genuine Birch, it cannot always reject this split.

There is an even quieter example. Elm, serial 7,570,433,154,318,733,254, agrees with Birch on the last mark alone. Keep Birch on the first 24. One wire from Elm, all five from Elm, or none from Elm give the same numbers. Only the middle case and the last case use a whole source. Checking data equality against both intact words still misses the one-wire swap.

## Move the decision to the last switch

PECAN now owns that switch. The two inputs stay separate until the circuit makes its choice. Each wire has two local enables. Think of them as permission to select an isolated digital copy from A or B. These signals determine which port the switch takes. They have to describe the actual point of selection. A delayed report of a command cannot establish that.

| Enabled paths on A | Enabled paths on B | Internal byte sent to the existing reader |
|---|---|---|
| 11111 | 00000 | The complete byte at port A |
| 00000 | 11111 | The complete byte at port B |
| Every other pair | | 01111111 (refuse) |

There are four settings per wire. The 4⁵ = 1,024 combinations consist of two whole choices, 30 splits with one path per wire and 992 with at least one gap or overlap. The circuit selects a complete byte or emits its refusal value. There is no need to electrically join two driven outputs. The switch treats quiet and status slots just as strictly as payload.

When the word reaches the ordinary decoder, one bit of information about the routes is sufficient. Was the whole-source rule met? The refusal byte carries the negative answer in the existing eight-bit input. The indistinguishable histories above show why zero additional information about the route cannot suffice for a strict detector. This is a statement about the distinction that must reach the decision, with no claim that the switching fabric can physically use only one signal.

## Why the last tick counts

Run starts low. With run high the original decoder examines positions 1–25 as payload, 26–32 as quiet and 33 as ready. These are sender ticks 144–168, 169–175 and 176.

- Every payload byte must lie in 0…31. The top three bits of 01111111 contain two ones.
- Every quiet byte must be zero.
- Ready must equal 00100000.

So 01111111 fails at all 33 positions. If a position fails, the decoder’s existing bad bit stays set until reset. On the last edge, done and bad update together. The settled acceptance output requires done and a clear bad bit. A fault on that very edge therefore suppresses the name. Zero serial alone has no special meaning because serial zero is valid. Read accept too.

If no position fails the route check, the decoder receives exactly the selected bytes. Any whole-source schedule remains possible. In the folded format each legitimate name is a degree-at-most-12 polynomial evaluated at 25 different points. Any accepted polynomial agrees with at least one of the two senders on at least 13 points. Their difference has more roots than its degree and must vanish. The returned serial belongs to a contributor. The source may change between marks. A valid name does not establish that only one Ember took part.

The argument covers every one of the 1,024³³ route schedules under this contract. It uses a proof by cases. The finite tests do not enumerate that space.

## A second margin and its limit

The refusal byte differs in at least two places from every legal payload byte, seven from idle and six from ready. Flipping at most one bit of an already rejected byte cannot turn it legal. This also holds with such an upset on each rejected slot. Serial 8 needs 11111 at the last mark. Change 01111111 by XOR with 01100000 and it becomes 00011111. The test tried all 256 byte masks. Only this two-bit change rescued that trace.

The margin applies after the switch has already decided to refuse. It does not protect the routing controls, a defective switch or the decoder itself. The internal refusal value must stay inside this private data path.

## Unresolved

The circuit can check a split at the observed boundary. If the mixture arrives at an input that looks like a single port, a later monitor cannot reconstruct the routes. A hidden change after qualification is also outside the guarantee. The misplaced observation control reproduces false Birch. Short pulses wholly between sample edges went unseen. Reset discards the decision and requires fresh phase alignment. The trial assumes stable, synchronous inputs. There is no independent evidence here about analog settling, actual contact sensing, timing closure, stuck controls that uniformly pick the wrong whole port, or authentication of a physical Ember. The lamp’s permission logic is independent.
