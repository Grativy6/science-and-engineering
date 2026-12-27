# First Light map

## Human notes

27 December 2026 · Christopher D. Pang asked Hearthline Engineering to publish both hardware startup schedules and the synthetic tests.

## Routes

- [Guide](README.md) · [Download](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/first-light/First-Light.html) · [Timing](design.md) · [Release edge](same-prefix.md) · [Replay](verify_light.py) · [Results](results.json)
- [Hardware top](top.sv) · [Scanner](walk.sv) · [Endpoint lanes](envelopes.sv) · [Private selector](resolve.sv) · [Field layout](format.svh) · [Existing online gate](../no-catalog/gate.sv)
- [Block comparison](build.py) · [Private test ports](inspect.sv) · [Reference stream](scan.cpp) · [Full boot](measure.py) · [Clock driver](wake.cpp)
- [Interruptions](cuts.py) · [Cut bench](interruption.cpp) · [Structural checks](structure.py) · [Viewer builder](page.py) · [Page template](scope.html.in)

## Unresolved

Actual frequency, physical retention and timing through real hardware are unmeasured. The first design target for fewer ticks is the crate search.
