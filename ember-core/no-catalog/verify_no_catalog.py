"""Reproduce the arithmetic decoder and optionally the clocked gate."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="also build and verify both Verilated gates")
    args=cli.parse_args()
    expected=json.loads((HERE/"results.json").read_bytes())
    sp.run([sys.executable,"-B","page.py","--check"],cwd=HERE,check=True)
    jobs=["lower","sweep"]+(["clock"] if args.clock else [])
    with tempfile.TemporaryDirectory(prefix="no-catalog-") as tmp:
        for job in jobs:
            dest=Path(tmp)/(job+".json")
            sp.run([sys.executable,"-B",job+".py",dest],cwd=HERE,check=True)
            actual=json.loads(dest.read_bytes())
            if job=="sweep":
                for key in ("elapsed_us","elapsed32_us"):del actual[key]
            if actual!=expected[job]:raise ValueError("different "+job+" result")
            print("PASS fresh",job,"results",flush=True)


if __name__=="__main__":
    main()
