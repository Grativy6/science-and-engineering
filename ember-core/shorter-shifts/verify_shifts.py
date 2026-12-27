"""Check saved measurements and optionally rebuild the seven experiments."""
from pathlib import Path
import argparse
import json
import subprocess as sp
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock", action="store_true", help="recompile and compare all measurements")
    args = parser.parse_args()
    sp.run([sys.executable, "-B", "page.py"], cwd=HERE, check=True)
    if not args.clock:
        return
    expected = json.loads((HERE/"results.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="shift-check-") as tmp:
        root = Path(tmp)
        previous = {"twins": "edges", "order": "twins"}
        for task in ["count", "streams", "boots", "cost", "edges", "twins", "order"]:
            target = root/(task+".json")
            sources = [root/(previous[task]+".json")] if task in previous else []
            sp.run([sys.executable, "-B", task+".py", *sources, target], cwd=HERE, check=True)
            name = "checked-streams" if task=="streams" else task
            if json.loads(target.read_bytes()) != expected[name]:
                raise ValueError("different "+task+" results")
            print("PASS fresh",task,"results",flush=True)


if __name__ == "__main__":
    main()
