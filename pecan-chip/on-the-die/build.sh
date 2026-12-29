#!/usr/bin/env bash
set -eu
src=$(cd "$(dirname "$0")" && pwd)
dest=${1:?build directory}
prev="$src/../at-retirement"
math="$src/../../ember-core/math_unit.sv"
if [[ -d "$src/baseline" ]];then prev="$src/baseline";math="$prev/math_unit.sv";fi
cd "$dest"
python3 -B - <<'PY'
from pathlib import Path
import struct
rom=Path('review.bin').read_bytes()
assert 0<len(rom)<=32768
Path('firmware.hex').write_text(''.join(f'{i:08x}\n' for i in struct.unpack('<8192I',rom.ljust(32768,b'\0'))))
PY
verilator -Wno-fatal --cc --exe --build -j 2 -O3 --top-module local_review --Mdir "$dest/obj" \
  "$src/review_cpu.sv" "$src/local_review.sv" "$math" \
  "$prev"/{offer,ember_offer_core,retirement_gate,ember_pecan}.sv "$src/sim.cpp"
