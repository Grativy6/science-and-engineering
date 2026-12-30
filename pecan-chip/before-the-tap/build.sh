#!/usr/bin/env bash
set -eu
src=$(cd "$(dirname "$0")" && pwd)
dest=${1:?new build directory}
prev="$src/../at-retirement"
math="$src/../../ember-core/math_unit.sv"
if [[ -d "$src/baseline" ]]; then prev="$src/baseline"; math="$prev/math_unit.sv"; fi
mkdir -p "$dest"; cd "$dest"
python3 -B "$src/derive.py"
python3 -B "$src/font.py"
python3 -B - "$src/review.bin" <<'PY'
from pathlib import Path
import struct,sys
rom=Path(sys.argv[1]).read_bytes()
assert len(rom)<=32768
Path('firmware.hex').write_text(''.join(f'{i:08x}\n' for i in struct.unpack('<8192I',rom.ljust(32768,b'\0'))))
PY
verilator -Wno-fatal --cc --exe --build -j 2 -O3 --top-module before_tap --Mdir "$dest/obj" \
  "$src"/{display_cpu,consent,screen,before_tap}.sv "$math" \
  "$prev"/{offer,ember_offer_core,retirement_gate,ember_pecan}.sv "$src/bench.cpp"
