"""Recompute the closed observation classes, viewer and optional hardware trials."""
import argparse
import json
from pathlib import Path
import tempfile
from knowledge import HERE, require
from closure import examine
from viewer import build


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock", action="store_true", help="compile and exercise the chip bench")
    args = cli.parse_args()
    saved = json.loads((HERE/"results.json").read_bytes())
    require(set(saved)=={"closure","hardware"}, "record keys")
    require(examine()==saved["closure"], "finite replay differs")
    require(build()==(HERE/"The-Second-Answer.html").read_text(encoding="utf8"), "page differs")
    stat,bench = saved["closure"]["stats"],saved["hardware"]["bench"]
    require((stat["exact"],stat["holds"])==(bench["clear"],bench["held"]), "totals differ")
    print("PASS recorded signals, complete closure and standalone viewer")
    if args.clock:
        from hardware import exercise
        with tempfile.TemporaryDirectory(prefix="second-answer-") as td:
            result = exercise(Path(td))
        require(json.loads(json.dumps(result))==saved["hardware"],"clocked experiment differs")
        print("PASS fresh clocked replay")


if __name__=="__main__":
    main()
