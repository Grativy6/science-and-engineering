# Across the Gap

[Play](Across-the-Gap.html) · [Resident bench](Bench.html) · [Hold the Light](Hold-the-Light.html) · [Verification and controls](reports.md#across-the-gap)

Can the panel remember a flash missed by all three slow reports? Which part of the signal path must remain under continuous observation? The difference between a missed report and an unobserved event decides the answer.

**The panel has to observe a break somewhere. The extra return wire can be quiet when the break happens.** A local circuit keeps the loss of permission until a later read. The original resident, three observations, owner contact, grant and last veto still have their own jobs.

## Try it

1. Open **Wire off**. A is requested. B flashes at tick 26.5. The three normal reports all say A. One raw optical path sees B before its reporting filter. The extra line is off.
2. At the next read, the direct level has recovered. The panel with memory continues to withhold its high signal. The latter prevents the vote and leaves all seven grant positions empty. The direct-level control votes on 28 and starts the lamp at 46.
3. Choose **Clean press**. Four enabled slots per 20 pass this test. Three cause a false refusal because the reply is still in flight. These are a particular link delay and window alignment. They are neither a hardware speed measurement nor a general minimum.
4. Choose **No optical trace**. Even the unfiltered optical path now misses the event. The monitored electrical drive changed, so the current contact can still withdraw permission.
5. Choose **Beyond the taps**. Only the light at the face changes. Both circuits accept. The observer in the test fixture is the only one with the missing information.

## What crosses what

~~~text
 local card drive  ──────────► emitter ─────────► light at face
          │                       │                      │
   per-lamp current          raw optical          fixture observer
          │                  threshold             (test only)
          │                       ├── slow reporting ──► original three checks
          └─► panel continuity ◄──┘
                      │
          one maintained permission
                      │       optional read windows
                      └───────────────► link ──► PECAN veto
~~~

The raw optical observation represents a signal before pulse rejection. The current tap is another physical observation of the per-lamp current pattern. Neither is an oracle. Current cannot establish that the right light reached an eye. An obstruction or optical change after both monitored points defeats this arrangement. When **all three pickups** truly miss the event, the electrical path helps only if it sees a corresponding change.

The [panel](gap_panel.sv) starts closed. On an eligible card acknowledgment, one A or B register can be set if both local contacts agree with that exact request. Either contact dropping or losing supply clears the corresponding register without a reader edge. The high cannot return until another trusted arm. The local registers encode intact A, intact B or closed. The outbound signal is one bit. A version with just one register borrows a separate stable reference. Replacing the reference can change its result.

The [reader](gap_root.py) checks the return during review, before each programming pulse and on the final release decision. A high cannot substitute for an approved local proposal or a human press. A low can refuse a good request. The input must actually represent the panel. **Stuck high** leaves a broken path that appears good. **Unplug** contrasts that with a temporary disconnection that recovers after the panel has remembered a break.

## A limit no memory capacity fixes

Consider two runs of the same deterministic circuit from the same initial state. If all its inputs agree at every event, so do its next state and outputs. Repeating that argument gives equal histories regardless of register count. The [paired checks](gap_run.py) compare the same circuitry across runs and remove only signals outside that observer's boundary.

- A local latch watching the three filtered reports still misses every one of the 1,140 short excursions that never reach them.
- The earlier pickup or driver contact sees an interruption in those cases. The stored break changes the next answer.
- A change beyond every available observation leaves the clean history intact. All nine comparison designs start on all 912 of those adverse cases.
- One-bit reporting also loses distinctions. A lamp swap, darkness, two simultaneous lamps, false current alarm and false optical alarm have the same sender drop, arrival and recorded reader history. No computation at the receiver can identify which one occurred from that evidence alone.

## When a continuous wire suffices

With the ideal immediate link, PECAN's earlier continuous clear already catches a short interruption. The panel need not duplicate that state. A slower link in this fixture consumes 2.5 slots and rejects pulses shorter than that. The panel's retained low survives this delay. At a decision edge of 46 a break at 45.85 arrives in time. A break at 45.90 reaches the receiver too late. Memory cannot recall an action already started.

In the [intermittent test](gap_burst.py) a scheduled read window gates the additional transmit line before the delay. The local pickup and registers remain active. Only this extra data line is duty-cycled. The other connections and local clock are still present. The width-four window starts three slots before the sample and extends through its slot. A healthy high crosses half a slot before the sample. Width three starts two slots before it, so the high arrives half a slot after it. The result is specific to these phases, the modeled delay and the discrete read schedule.

## Cost

| Installed version | Flip-flops | Mapped cells in two orders | Library area |
|---|---:|---:|---:|
| Hold the Light | 93 | 1,049 / 1,065 | 1540.406 / 1555.302 |
| Local A and B states | 95 | 1,124 / 1,073 | 1614.354 / 1579.242 |
| Single state with a reference | 94 | 1,142 / 1,133 | 1626.590 / 1626.058 |
| Live level to a continuous receiver | 93 | 1,080 / 1,109 | 1583.498 / 1589.350 |
| Memory after reporting | 95 | 1,062 / 1,090 | 1570.996 / 1603.182 |

The reference version saved one register but used more total mapped cells in both orders. Counting flip-flops alone would have reversed the choice. For this fixture I would keep the two local states and the single permission return. A clean run adds no reader steps. The mapped estimates include the digital sender and reader, with separate transmit and receive pins. They exclude electrical and optical sensing, reference provision, conditioning, physical link, scheduling of read windows, retained memory, power, clock distribution, wiring and layout.

## Unresolved

A real circuit needs bounds on the shortest detectable interruption, comparator and reset timing, the latest safe arrival at the reader, and what access the optical pickup actually has to the face. A high wire that can become stuck or be substituted is a remaining assumption. Loss of panel power closes the opportunity but does not preserve the cause in nonvolatile memory. No devices were connected.
