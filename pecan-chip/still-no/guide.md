# Still No · replay guide

[View the 20 turns](Still-No.html) · [Design](argument.md)

The viewer works offline. Select **Same OFFER**, click **Visit refusal**, then compare **New words** and **Reboot**. Visit **Reopen** and **New approval** separately. The report 11 marks a local spend signal. Physical light was not measured.

## Public checkout

The commands in the next section describe the **standalone ZIP**. In the repository run `python3 -B replay.py --all` to run the original RTL with saved controls and the symbolic test, and `python3 -B clocked.py --gates` for the mapped replay. These require Icarus, vvp, Yosys and berkeley-abc. The optional live kernel command in the checkout is `python3 -B replay.py --live`. The checkout uses adjacent RTL from the earlier studies.

## Checks

Python 3.11 or later is required. Use assertions. The first command needs only the standard library. The second runs the kernel and host checks. The third adds a live clocked simulation. The last command independently checks the original slot controller.

```sh
python3 -B replay.py
python3 -B replay.py --host
python3 -B replay.py --all
python3 -B formal.py
```

The live host uses the A0BK v0.2.0 candidate package and a compatible Pydantic 2 release (tested with 2.14.3). Point A0BK_ROOT at an authorized local checkout of revision 69b96159048f8fb0ef78db1ca7986f05b1aeac60 containing src/a0bk_kernel, or install the matching package. The standalone kit excludes that separate private dependency. The recorded trace and viewer require neither the kernel nor a database.

The clocked run requires iverilog and vvp with interactive input. On Windows the optional PECAN_WSL_TOOLS environment variable can name a Linux tools root containing usr/bin and usr/lib/x86_64-linux-gnu. The separate symbolic command uses Yosys and berkeley-abc on the path. Temporary SQLite histories are created in scratch directories. The kit includes the five original RTL sources required by the fixture.

[Kernel binding](kernel.py) · [SQLite history](memory.py) · [Policy adapter](crossing.py) · [Host loop](demo.py) · [Fixture](lamp.sv) · [Results](observed.json) · [Regression cases](verify.py)
