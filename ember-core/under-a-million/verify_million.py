"""Validate the saved comparison or replay the full synthetic hardware suite."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="compile and rerun all five checks")
    args=cli.parse_args()
    sp.run([sys.executable,"-B","page.py","--check"],cwd=HERE,check=True)
    if not args.clock:
        return
    expected=json.loads((HERE/"results.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="million-check-") as td:
        for job in ("proof","compare","system","limits","structure"):
            dest=Path(td)/(job+".json")
            sp.run([sys.executable,"-B",job+".py",dest],cwd=HERE,check=True)
            actual=json.loads(dest.read_bytes())
            if actual!=expected["final-structure" if job=="structure" else job]:
                raise ValueError("different "+job+" result")
            print("PASS fresh",job,"results",flush=True)


if __name__=="__main__":
    main()
