"""Verify the player, or rebuild the two startup circuits from scratch."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="rebuild and run all four checks")
    args=cli.parse_args()
    sp.run([sys.executable,"-B","page.py","--check"],cwd=HERE,check=True)
    if not args.clock:
        return
    expected=json.loads((HERE/"results.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="first-light-") as td:
        for job in ("build","measure","cuts","structure"):
            dest=Path(td)/(job+".json")
            sp.run([sys.executable,"-B",job+".py",dest],cwd=HERE,check=True)
            actual=json.loads(dest.read_bytes())
            if actual!=expected["final-build" if job=="build" else job]:
                raise ValueError("different "+job+" result")
            print("PASS fresh",job,"results",flush=True)


if __name__=="__main__":
    main()
