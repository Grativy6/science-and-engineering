"""Recompute the complete direct/catalog comparison and optional clock fixtures."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile
import audit
import clock24
import clock56
from compact import HERE,require


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="exercise both adapters in Verilator")
    args=cli.parse_args()
    expected=json.loads((HERE/"results.json").read_bytes())
    require(set(expected)=={"audit","clock56","clock24"},"record keys")
    sp.run([sys.executable,"-B",HERE/"page.py","--check"],check=True)
    require(json.loads(json.dumps(audit.check()))==expected["audit"],"curve replay differs")
    print("PASS full future curves, owner slots and moves",flush=True)
    if args.clock:
        for name,module in (("clock56",clock56),("clock24",clock24)):
            require(Path(module.__file__).resolve()==HERE/(name+".py"),"wrong adapter")
            with tempfile.TemporaryDirectory(prefix=name+"-") as td:
                data=module.clock(Path(td))
            require(json.loads(json.dumps(data))==expected[name],name+" differs")
        print("PASS both fresh hardware replays")


if __name__=="__main__":
    main()
