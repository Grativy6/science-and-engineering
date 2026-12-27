"""Rebuild the finite observation graph and optionally replay both RTL checks."""
import argparse
import json
from pathlib import Path
import tempfile
import audit
from harvest import HERE, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock", action="store_true", help="also compile and check the paired circuit")
    args = parser.parse_args()
    saved = json.loads((HERE / "results.json").read_bytes())
    require(set(saved)=={"audit","rolling","compare_rtl"}, "unexpected records")
    actual = json.loads(json.dumps(audit.check()))
    require(actual==saved["audit"], "two-date graph or witness differs")
    print("PASS complete observation graph and backward disclosure example", flush=True)
    if args.clock:
        import compare_rtl
        import rolling
        with tempfile.TemporaryDirectory(prefix="peach-replay-") as folder:
            tmp = Path(folder)
            record = rolling.check(rolling.build(tmp),tmp)
        require(json.loads(json.dumps(record))==saved["rolling"], "clock trial differs")
        require(compare_rtl.check()==saved["compare_rtl"], "control comparison differs")
        print("PASS fresh hardware results and solver outcomes")


if __name__=="__main__":
    main()
