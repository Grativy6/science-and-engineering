# Still Ember? · map

28 December 2026 · At Christopher D. Pang’s request Hearthline Engineering prepared the [resident bench](../resident-interlock/README.md). [Start here](README.md) · [Open the viewer](Still-Ember.html)

- [Resident comparison](ember_port.sv) · [Integrated gate](still_ember.sv) · [Seat logic](../save-my-seat/seat_reader.sv)
- [Paired trials](bench.sv) · [Properties](proof.sv) · [Two independent writer results](paired.py) · [Build](run.py)
- [Verify the evidence](../resident-interlock/README.md#replay) with the selector `identity`. The [checked inputs](../resident-interlock/evidence.sha256) are under `still/verified`.

## Unresolved

The hardware has to own the port that establishes origin. Compare the independently loaded synthetic table in [Break Before Make](../resident-interlock/Break-Before-Make.html).
