# The final edge

[Clock trace](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/first-light/First-Light.html) · [Test driver](interruption.cpp) · [Results](results.json)

Take the three-tray request. In two simulated runs, the owner confirms the same request, the inventory is the same and permission stays open for the first eight request ticks. At the ninth edge, leave permission on in one run and withdraw it in the other.

| Request-relative tick | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Continuing permission, visible pulse | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Final withdrawal, visible pulse | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The two histories are identical until the final edge. The arithmetic can finish privately, but the public output must still be cancellable. Both reader widths returned three trays in the first run and silence in the second. The test concerns the modeled public wires only.
