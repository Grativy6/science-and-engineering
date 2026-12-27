"""Verify the saved one-lane bench or replay all eight experiments."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock", action="store_true", help="compile the readers and run the full suite")
    args=cli.parse_args()
    sp.run([sys.executable,"-B","page.py"],cwd=HERE,check=True)
    if not args.clock:
        return
    expected=json.loads((HERE/"results.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="crate-check-") as td:
        root=Path(td)
        def check(label,*cmd):
            out=root/(label+".json")
            sp.run([sys.executable,"-B",*cmd,out],cwd=HERE,check=True)
            if json.loads(out.read_bytes()) != expected[label]:
                raise ValueError("different "+label+" results")
            print("PASS fresh", label, "results", flush=True)
            return out
        check("checked-exhaust","exhaust.py")
        for job in ("streams","boots","cost"):
            check("final-"+job,"integrated.py",job)
        edges=check("final-edges","integrated.py","edges")
        check("final-twins","integrated.py","twins",edges)
        cuts=check("cuts","cuts.py")
        check("follow","follow.py",cuts)


if __name__=="__main__":
    main()
