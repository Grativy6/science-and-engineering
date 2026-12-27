"""Assemble the private bench from sibling sources in a fresh build directory."""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
PAST = LAB.parent / "under-a-million"
sys.path.insert(0, str(PAST))
import linker as old

# Two target configurations and a matched-width control on either side.
TARGETS = ((32, 2), (33, 1))
CONFIGS = TARGETS + ((32, 1), (33, 2))


def sources(folder, online=True, lanes=2):
    old.need(lanes in (1, 2), "only one and two shift lanes built here")
    paths = old.sources(folder, online, 1)
    # old.sources always creates a new folder. Only this temporary copy changes.
    prefix = folder / "prefix.sv"
    original = prefix.read_text(encoding="utf8")
    old.need(original.count("module walk #") == 1, "walk not unique")
    walk = original[original.index("module walk #"):]
    front = (LAB / "fold.sv").read_text(encoding="utf8")
    old.need(walk.count("LANES=1") == front.count("LANES=2") == 1, "lane parameter")
    prefix.write_text(front.replace("LANES=2", f"LANES={lanes}") + "\n" +
                      walk.replace("LANES=1", f"LANES={lanes}"), encoding="utf8")
    return paths


def compiled(tmp, bits, lanes, top, driver):
    tmp.mkdir(exist_ok=True)
    files = sources(tmp/"source", top == "first_light", lanes)
    if top == "inspect":
        files.append(PAST/"inspect.sv")
    if driver != "interruption.cpp":
        files.extend(old.PREV / f for f in old.EARLIER)
    files.append((PAST if driver in ("check.cpp", "reserved.cpp") else old.PREV)/driver)
    return old.build(tmp, bits, top, list(map(str, files)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Pass a new output directory and 1 or 2 lanes.")
    for file in sources(Path(sys.argv[1]).resolve(), True, int(sys.argv[2])):
        print(file.name)
