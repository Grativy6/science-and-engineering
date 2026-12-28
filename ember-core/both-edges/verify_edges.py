"""Check recorded answers, or rebuild both readers and run all eight tests."""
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
    with tempfile.TemporaryDirectory(prefix="edges-check-") as td:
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
        def guide(key):
            return fixture("pocket-guide",key)
        prior=guide("order")
        fixtures=[guide("timing"),guide("triples"),guide("boundary")]
        check("digits","digits.py")
        runs=check("timing","bench.py",*fixtures)
        check("contrast","contrast.py",*fixtures)
        check("control","control.py",fixtures[1])
        check("ordered","order.py",guide("choices"),fixture("sixteen-doors","full"))
        check("structure","structure.py")
        check("damage","damage.py",prior)
        check("bounds","bounds.py",prior,guide("choices"),runs)


if __name__=="__main__":
    main()
