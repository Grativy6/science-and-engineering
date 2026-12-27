# First Light · PECAN boot experiment

[**Download the offline clock trace**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/first-light/First-Light.html) · [Circuit and timing](design.md) · [The final edge](same-prefix.md) · [Results](results.json) · [Map](MAP.md)

How long does it take to turn a retained number back into a working permission gate? The cold path now runs in clocked SystemVerilog. The hardware receives the number and control signals. It reconstructs all the working fields internally. The previous C++ decoder serves as a test oracle.

| Rising edge after reset | 32-bit lab | 33-bit general |
| --- | ---: | ---: |
| End of full scan | 16,515,564 | 9,997,182 |
| Working fields valid | 16,515,606 | 9,997,224 |
| **Ready after neutral controls** | **16,515,607** | **9,997,225** |
| First request accepted | 16,515,608 | 9,997,226 |
| First reply if approved | 16,515,616 | 9,997,234 |

The smaller word costs **6,518,382 extra ticks**. It spends time excluding descriptions the two earlier labs never need. The general reader can count those ranges without running all the exclusion checks. This is one direct hardware implementation of the published ordering. It is not a speed limit.

## Try it

- Select **Three trays** and jump to **Find word**. Both designs match the saved interval at tick 425,837. No reply is allowed there. Jump to **Ready** to see how much work remains after the match.
- Select **Quiet**, then **Crate**. The private match time changes substantially. The public interface is silent during both scans.
- Press **One tick left**. Step forward, then toggle **Withdraw permission at release**. A legitimate answer or refusal pulses once under continuing permission. Withdrawal suppresses even that pulse.
- Switch clock rates. At an assumed 100 MHz the two ready times would be 165.156 ms and 99.972 ms. The rate menu changes only the conversion to seconds. Neither design has a measured maximum clock.

The player is a standalone replay of the compiled runs. It contains owner-only debug data. The hardware itself uses no firmware-generated certificate or lookup directory. The rate calculations exclude storage startup, clock stabilization and any delay in releasing reset.

## Reproduce

Clone the repository or extract [the ZIP](https://github.com/Grativy6/science-and-engineering/archive/refs/heads/main.zip). From this folder run under Linux with Python 3.11 or newer, Verilator 5.020, make, g++ and Yosys 0.33. The full hardware checks take several minutes and use temporary directories.

~~~sh
python3 -B verify_light.py
python3 -B verify_light.py --clock
~~~

The first command verifies that the page reproduces the recorded schedules. The second also rebuilds both circuits and compares all four trial groups. The [previous lab](../no-catalog/README.md) supplies the arithmetic reference and online controller.

## Unresolved

Can we predict that a whole group of crate arrangements is impossible and skip it without consulting the private key? That is the first speed experiment I would run. Actual clock closure, nonvolatile memory behavior and physical side channels remain open.
