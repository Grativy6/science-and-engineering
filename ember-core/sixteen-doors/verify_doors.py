"""Check recorded answers, or rebuild both readers and run all thirteen tests."""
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
    with tempfile.TemporaryDirectory(prefix="doors-check-") as td:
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
        check("arithmetic","widths.py")
        streams=check("full","streams.py")
        check("timing","boots.py")
        check("structure","cost.py")
        edges=check("edges","edges.py",streams,fixture("the-eighth-turn","edges"),fixture("the-eighth-turn","streams"))
        check("early","early.py",streams)
        check("pairs","pairs.py",streams)
        check("carry","carry.py",fixture("the-eighth-turn","carry"))
        check("continuity","continuity.py",edges,fixture("the-last-crate","cuts"))
        halves=check("sumcheck","halve.py")
        check("depth","depth.py",halves)
        check("gaps","gaps.py",streams)
        check("sample","sample.py",streams,halves)


if __name__=="__main__":
    main()
