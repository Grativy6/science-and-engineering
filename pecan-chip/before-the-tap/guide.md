# Before the Tap · replay guide

Open [the recorded panel](Before-the-Tap.html) offline. The host starts with the wrong label. Read the green panel, try **Change label**, then **Local OK** and **Tap simulated key** for a synthetic turn. **Held button** lets you try releasing it first. **Last veto** shows a successful signature and zero reviews. Cancel and restart navigate the recording. The browser never calls WebAuthn, handles a real key or connects to a lamp.

## Check the recording

From this folder, with Python 3 and assertions enabled, run

```sh
python3 -B replay.py
```

This checks the baseline input hashes, derived processor source, firmware digest, recorded outcomes, decoded raster hashes and exact HTML generation. It uses the standard library and does not simulate the processor.

## Run fresh trials

On a little-endian Linux host use Python 3 with cryptography, Bash, Verilator, make, a C++ compiler and Yosys with SAT support. Extract the full source kit first if running away from the bench. Use a directory with no spaces.

```sh
python3 -B replay.py --all
```

The build uses a temporary folder, two build jobs and the included ROM. The driver generates new ephemeral P-256 test material, compares the displayed words against a separate specification and checks the challenge before issuing each simulated reply. The final four columns are complete frame, challenge released, verification passed, one review. Fresh runs compare the outcomes and all three bitmaps. Exact cycle and stack counts can vary and are excluded from that comparison. The last seven checks cover controller ordering and six deliberately faulty variants.

## Optional ROM rebuild

Use an unpacked BearSSL 0.6 source tree, the riscv64-unknown-elf GCC 13.2.0 toolchain with RV32IM support and a new output folder.

```sh
python3 -B rom.py /path/to/bearssl-0.6 /path/to/new-build
```

The script compares the result against review.bin. The BearSSL 0.6 archive used here has SHA-256 `6705bba1714961b41a728dfc5debbe348d2966c117649392f8c8139efc83ff14`. The kit carries the BearSSL license in baseline. The [design note](design.md) specifies the trust assumptions and the meaning of a review.
