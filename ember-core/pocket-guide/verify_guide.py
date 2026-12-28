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
    with tempfile.TemporaryDirectory(prefix="guide-check-") as td:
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
        def doors(key):
            return fixture("sixteen-doors",key)
        prior=doors("full")
        plan=check("choices","profile.py",prior)
        streams=check("order","order.py",plan,prior)
        check("timing","timing.py")
        check("synthesis","structure.py")
        edges=check("boundary","edges.py",streams,doors("edges"),prior)
        check("short","early.py",streams)
        check("damage","damage.py",streams)
        check("pairs","pairs.py",prior)
        check("depth","depth.py",doors("sumcheck"))
        check("triples","inside.py",streams)
        check("carry","carry.py",doors("carry"))
        check("continuity","continuity.py",edges,fixture("the-last-crate","cuts"))
        check("gaps","gaps.py",prior)


if __name__=="__main__":
    main()
