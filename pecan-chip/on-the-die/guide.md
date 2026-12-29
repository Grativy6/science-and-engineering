# On the Die · synthetic kit

[View the tests](On-the-Die.html) · [Design](design.md)

The kit does not contain an owner profile, real approval or private key. Test keys are generated for the session. Check the saved record with Python 3.11 or newer, with assertions enabled.

```sh
python3 -B replay.py
```

For a fresh run use Linux with Bash, a C++ toolchain, make, Verilator, Python cryptography, Yosys and berkeley-abc. The recorded toolchain used Verilator 5.020 and Yosys 0.33. The run compiles the RTL into a temporary simulation, loads the bundled firmware, generates fresh synthetic credentials and checks all decisions. Tick counts may vary with the new inputs.

```sh
python3 -B replay.py --all
```

[Processor](review_cpu.sv) · [Gate](local_review.sv) · [Clock driver](sim.cpp) · [Input layout](frames.py) · [Scenarios](test_vectors.py) · [Formal runner](formal.py)

## Rebuilding the firmware

The [firmware](firmware/review.bin) was built from [verify.c](firmware/verify.c), local startup and memory support, the GCC runtime and [BearSSL 0.6](https://www.bearssl.org/). See the [BearSSL license](BearSSL-LICENSE.txt). The bundled image is for this simulated processor. It is not an installer or a YubiKey update.

To rebuild in a new output directory, use an unpacked BearSSL 0.6 source distribution and the riscv64-unknown-elf toolchain with RV32IM multilib support. The recorded build used GCC 13.2.0 and binutils 2.42. The source archive digest is 6705bba1714961b41a728dfc5debbe348d2966c117649392f8c8139efc83ff14.

```sh
bash compile.sh /absolute/path/to/bearssl-0.6 /absolute/path/to/new-build
cmp firmware/review.bin /absolute/path/to/new-build/review.bin
```

The replay checks the pinned binary digest and the original Ember Core and PECAN RTL digests. Earlier RTL is in baseline inside the standalone kit. The live build reports two known width truncations in the earlier floating-point unit. The two-slot OFFER program never issues floating-point instructions.
