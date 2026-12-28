# Last Pulse · map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering published Last Pulse with the grant gate, isolated recorder and timing assumptions. [Start](README.md) · [Bench](Last-Pulse.html) · [Model and sources](design.md) · [Results](reports.md)

- [Gate](pin_gate.sv) · [Seat rule](../save-my-seat/seat_reader.sv) · [Writer](witness_spi.sv) · [Connection](last_pulse.sv)
- [Paired trials](bench.sv) · [Identity predicate](identity_check.sv) · [Tag reconstruction](recovery_check.sv) · [Implementation comparison](pair_check.sv) · [Build and analysis](test_logic.py)
- [Capacitance solver](reserve.py) · [Viewer template](player.html.in) · [Checks](replay.py)

## Unresolved

Measure the independent approval path and durable grant interface before refining the optional recorder. See [the physical assumptions](design.md#unresolved).
