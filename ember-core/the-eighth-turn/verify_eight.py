"""Check recorded answers, or rebuild both readers and run all fifteen tests."""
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
    with tempfile.TemporaryDirectory(prefix="eight-check-") as td:
        root=Path(td)
        def check(label,*cmd):
            out=root/(label+".json")
            sp.run([sys.executable,"-B",*cmd,out],cwd=HERE,check=True)
            if json.loads(out.read_bytes()) != expected[label]:
                raise ValueError("different "+label+" results")
            print("PASS fresh",label,"results",flush=True)
            return out
        def fixture(lab,key):
            out=root/("prior-"+lab+"-"+key+".json")
            data=json.loads((HERE.parent/lab/"results.json").read_bytes())
            out.write_text(json.dumps(data[key]),encoding="utf8")
            return out
        check("widths","widths.py")
        streams=check("streams","streams.py")
        boots=check("boots","boots.py")
        check("cost","cost.py")
        edges=check("edges","edges.py",streams,fixture("four-paths","edges"),fixture("four-paths","streams"))
        check("early","early.py",streams)
        check("pairs","pairs.py",streams)
        check("carry","carry.py",fixture("four-paths","carry"))
        check("continuity","continuity.py",edges,fixture("the-last-crate","cuts"))
        halves=check("halve","halve.py")
        check("depth","depth.py",halves)
        check("gaps","gaps.py",streams)
        check("seams","seams.py",halves)
        check("seventeen","sample.py",streams,halves)
        check("bounds","bounds.py",streams,boots)


if __name__=="__main__":
    main()
