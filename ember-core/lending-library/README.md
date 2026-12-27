# The Lending Library · PECAN × Ember Core

[**Download the interactive library**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/lending-library/The-Lending-Library.html) · [Design](design.md) · [Map](MAP.md) · [Signals](signals.json)

One fact helps pack a crate. Does that mean it can also be used to print a courier label? This simulation assigns six independent uses to each of ten typed records. A calculation needs the requested use on **all of its original inputs**, even when the result omits them.

## Play

1. Start on Dispatch. Five of six inputs permit the job. Request, confirm and try to release. The courier receives nothing.
2. Select Pack. The same fruit and capacity facts can release three trays with one spare place.
3. Return to Dispatch and allow tray capacity. Confirm the named tool, then withdraw its capacity permission before release. Reinstating the permission cannot revive the canceled request.
4. Try again with all six uses authorized. The courier gets two crates and three kilograms rounded up. The browser makes no external delivery.

The top panel is a simulated owner view. The permission table uses measured decisions for fixed example values. The lower panel replays three hardware experiments separately. The public model uses synthetic weights and symbols. The procedures operate entirely offline.

## Reproduce the study

Download the [repository ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip) or clone it. Run from this folder using Python 3.11 or newer. The first command checks the recorded decisions and embedded viewer using the standard library.

~~~sh
python3 -B verify_library.py
python3 -B verify_library.py --clock
~~~

The second command also needs Linux or WSL with Verilator, make, a C++17 compiler and Yosys. It builds temporary simulations, checks every ten-slot permission pattern for each tool, exercises the policy controller and runs three dual-context trials. It can take several minutes. The controller test library is built in a temporary folder. No private model or external service is required.

## Unresolved

Controlling delivery does not control what a recipient can deduce from combined answers. Knowing the tray capacity and receiving the packing report can reveal the original fruit count. Can a reader remember enough about prior disclosures to detect that problem?
