"""Check recorded answers, or rebuild four one-lane readers and run all eleven tests."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE=Path(__file__).resolve().parent


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock", action="store_true", help="compile and check all readers")
    args=cli.parse_args()
    sp.run([sys.executable,"-B","page.py"],cwd=HERE,check=True)
    if not args.clock:
        return
    expected=json.loads((HERE/"results.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="sunflower-check-") as td:
        root=Path(td)
        def check(label,*cmd):
            out=root/(label+".json")
            sp.run([sys.executable,"-B",*cmd,out],cwd=HERE,check=True)
            if json.loads(out.read_bytes()) != expected[label]:
                raise ValueError("different "+label+" results")
            print("PASS fresh",label,"results",flush=True)
            return out
        check("sweep","sweep.py")
        streams=check("streams","streams.py")
        check("boots","boots.py")
        check("cost","cost.py")
        phases=check("phases","phases.py")
        check("oracle","oracle.py")
        check("edges","edges.py",streams,phases)
        extra=check("full-packing","packed.py")
        check("depths","exact_edges.py",extra,phases,streams)
        guard=root/"previous.json"
        guard.write_text(json.dumps(json.loads((HERE.parent/"the-short-list"/"results.json").read_bytes())["receipts"]),encoding="utf8")
        check("guard","guard.py",guard)
        check("paired","paired.py")


if __name__=="__main__":
    main()
