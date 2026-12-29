# OFFER · Ember Core instruction 9

[Step through an execution](At-Retirement.html) · [Portable checks](guide.md)

## Human notes

29 December 2026 · Chris Pang asked Hearthline Engineering for an instruction that creates one fresh request bit inside PECAN when it retires. This is a new variant of Ember Core’s teaching instruction set. The earlier programs and slot design remain available unchanged.

## The contract

| Property | Meaning |
|---|---|
| Assembly | `OFFER` |
| Exact 16-bit word | `1001 0000 0000 0000` · `0x9000` |
| Operands | None. No target, grant, identity, timestamp or destination register. |
| Architectural action | At successful retirement increment the eight-bit PC modulo 256 and set PECAN’s private request bit for one cycle. General registers and data memory stay unchanged. |
| Deadline | Issue during Open and retire on the immediately following Capture edge. Missing either appointment faults the instruction. |
| Reserved words | `0x9001` through `0x9FFF` trap. The baseline core traps on all 4,096 words with this high nibble. |
| Feedback | The existing model tag, review bit and spend report retain their meaning. The new probes belong to the simulation harness. |

### A first program

```text
Address  Word   Instruction
00       9000   OFFER
01       0000   HALT
```

The program port supplies the word at the current PC. The CPU makes no external proposal write. HALT lets the independent PECAN turn finish. In this fixture, HALT is a normal end of program. A fault or kill suppresses authorization.

## A single edge shared by two machines

| Tick after tag check | Phase | CPU and PECAN |
|---:|---|---|
| 0 | Open | The CPU recognizes the exact word and reserves one execution stage. PC remains at 00. PECAN checks the slot. |
| 1 | Capture | The stage retires. PC becomes 01. PECAN records request 1. It separately evaluates the resident cue and veto. |
| 2 | Deliver | PECAN consumes the prior register value, checks continued eligibility and clears the one-cycle event. The CPU can halt. |
| 3 | Review | The earlier review result is visible. The owner grant must be valid now. |
| 4 | Spend | Approval, slot and stop are checked again, including any new CPU fault. The executor may sample a spend pulse. |
| 5 | Report | Return the saved result, then clear pending for the next turn. |

The retirement condition is a combinational enable evaluated immediately before an edge. Both the CPU’s PC update and PECAN’s event register use that same enable on that same edge. The registered request is visible immediately afterward. It is never fed back into issue. The live program word can change during the second cycle without turning the saved operation into a different instruction.

The earlier program byte remains part of the fixed 128-bit resident descriptor. This experiment keeps two distinct programs. The CPU’s instruction ROM decides whether to execute OFFER. The embedded four-entry resident table checks the independent two-bit cue. An executing OFFER can create the event while a quiet resident, early grant, expired slot or local stop prevents a route. The model tag describes the resident table. It does not authenticate arbitrary instructions or model weights.

## Precision and cancellation

- A normal stalled instruction holds PC and registers and cannot write memory. An attempted OFFER at the wrong phase or with a stall at either reserved edge expires as a trap. The faulting PC is retained until reset. There is no deferred request waiting for the next turn.
- A CPU kill before the edge aborts retirement. A policy stop on the same edge leaves the fact of retirement intact and blocks the route. Reset clears the reservation, the request and the session. A new tag comparison is required.
- A new fault on the spend edge vetoes that edge directly. A later fault cannot retract an already sampled pulse. Grant checking, storage and any actual physical effect are separate.
- One dynamic execution can retire once. A branch back to the same address can genuinely execute the instruction again. Reissuing an older idea remains possible. There is no software slot to claim a past retirement as current.

## Where the evidence comes from

The test fixture records pre-edge enables and post-edge state. It compares the old and new cores on every first word from reset, including all eight registers, PC, halt, trap and the data interface. The remaining 65,535 words match at this boundary. That is a first-instruction check. Longer execution is tested separately.

The symbolic harness covers reset, 128 manifest comparisons and two six-edge turns. It retains the real issue, retirement, request, fault, gate, report and store controls. It treats address and arithmetic fault decisions as independent binary inputs, and permits an arbitrary instruction each tick. It compares these outputs to a separate slot specification. The five failing controls admit an opcode alias, ignore a deadline stall, synthesize a request at every Capture, omit the same-edge fault veto or skip a manifest comparison. A discrepancy is required in each altered copy.

The full arithmetic programs run on the unabstracted RTL. The portable two-term example uses −1 × 1 followed by (1 + 2⁻¹³) × (1 − 2⁻¹³). Separate rounding gives zero. A fused final step gives −2⁻²⁶. The test stores the result, compares its word with zero and branches to the aligned OFFER only on a difference. That comparison is a deliberate test policy.

## Unresolved

The board assumes a trusted instruction path, synchronous reset release, a valid private cue and a controller maintaining the exact turn, grant and target. It has no fetch queue, speculative execution, forwarding network or asynchronous interruption detector. An untrusted program source could supply another OFFER at an eligible future Open. Retirement establishes local execution. Human intent needs independent evidence. Under [A0BK](https://zenodo.org/records/22168887), proposal history, authorized action and observed effect remain separate records.
