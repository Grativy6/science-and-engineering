"""Recompute the disclosure and import checks, with an optional Verilator bench."""
import argparse
import json
from pathlib import Path
import tempfile

import device
import census
import check_log
from profiles import HERE, require


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="also compare the compiled circuits")
    args = cli.parse_args()
    expected = json.loads((HERE/"results.json").read_bytes())
    require(set(expected)=={"census","check_log","device"},"records")
    for key,fn in (("census",census.check),("check_log",check_log.check)):
        require(json.loads(json.dumps(fn()))==expected[key],key+" replay differs")
    print("PASS observation graph and transcript import",flush=True)
    if args.clock:
        require(Path(device.__file__).resolve()==HERE/"device.py","wrong reader module")
        with tempfile.TemporaryDirectory(prefix="listener-") as td:
            actual = device.experiment(Path(td))
        require(expected["device"]==actual,"clock results differ")
        print("PASS hardware fixtures")


if __name__=="__main__":
    main()
