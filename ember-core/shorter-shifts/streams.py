"""Expand every emitted group at a held clock edge against No Catalog."""
from compose import CONFIGS, compiled, old
from pathlib import Path
import sys, tempfile

# Public address counts and logical block counts are prior format invariants.
def scan(tmp, bits, lanes):
    unit = compiled(tmp,bits,lanes,"inspect","check.cpp")
    r = old.json.loads(old.run(tmp,unit))
    old.need(r["bits"] == bits and r["walk_done"] == 1 + sum(r["ticks"]), "timing")
    old.need(sum(r["counts"]) == r["blocks"] == (790311 if bits == 32 else 1304749), "blocks")
    old.need(r["largest_batch"] == 420 and sum(r["counts"][3:6]) == r["prefix_checks"]
             and sum(r["physical"][3:6]) == r["prefix_groups"], "coverage")
    r["lanes"] = lanes
    print("PASS", bits, lanes, r["blocks"], r["ticks"], r["walk_done"], flush=True)
    return r


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="fold-stream-") as root:
        data = [scan(Path(root)/f"{b}-{n}",b,n) for b,n in CONFIGS]
    if len(sys.argv) == 2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            old.json.dump(data,out,indent=1)
