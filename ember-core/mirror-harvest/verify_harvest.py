"""Check recorded answers, or rebuild the compact reader and run all nine tests."""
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
    with tempfile.TemporaryDirectory(prefix="harvest-check-") as td:
        root=Path(td)
        def check(label,*cmd):
            out=root/(label+".json")
            sp.run([sys.executable,"-B",*cmd,out],cwd=HERE,check=True)
            if json.loads(out.read_bytes()) != expected[label]:
                raise ValueError("different "+label+" results")
            print("PASS fresh",label,"results",flush=True)
            return out
        def fixture(lab,key):
            out=root/("prior-"+key+".json")
            data=json.loads((HERE.parent/lab/"results.json").read_bytes())
            out.write_text(json.dumps(data[key]),encoding="utf8")
            return out
        check("count","count.py")
        streams=check("full-streams","streams.py")
        check("boots","boots.py")
        check("cost","cost.py")
        check("oracle","oracle.py")
        edges=check("edges","edges.py",streams,fixture("the-short-list","streams"))
        cuts=fixture("the-last-crate","cuts")
        check("continuity","continuity.py",edges,cuts)
        check("checked-carry","carry.py",cuts,fixture("the-short-list","receipts"))
        check("orchard","orchard.py")


if __name__=="__main__":
    main()
