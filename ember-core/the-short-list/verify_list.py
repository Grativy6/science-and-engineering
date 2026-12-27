"""Check recorded answers, or rebuild both one-lane readers and all eight tests."""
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
    with tempfile.TemporaryDirectory(prefix="list-check-") as td:
        root=Path(td)
        def check(label,*cmd):
            out=root/(label+".json")
            sp.run([sys.executable,"-B",*cmd,out],cwd=HERE,check=True)
            if json.loads(out.read_bytes()) != expected[label]:
                raise ValueError("different "+label+" results")
            print("PASS fresh",label,"results",flush=True)
            return out
        check("thresholds","thresholds.py")
        check("oracle","oracle.py")
        check("receipts","receipts.py")
        stream=check("streams","streams.py")
        check("boots","boots.py")
        check("cost","cost.py")
        edges=check("edges","edges.py",stream)
        cuts=root/"cuts.json"
        cuts.write_text(json.dumps(json.loads((HERE.parent/"the-last-crate"/"results.json").read_bytes())["cuts"]),encoding="utf8")
        check("continuity","continuity.py",edges,cuts)


if __name__=="__main__":
    main()
