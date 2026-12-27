"""Clock three public library trials using the same two-context model."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from simulate import SOURCES,execute
sys.path.pop(0)

def clock():
    files=SOURCES[:8]+["just-the-messenger/messenger.sv","two-desks/two_desks.sv",
        "two-desks/desk_lab.sv"]+["three-bits-home/tray.sv"]+["lending-library/"+f for f in
        ("recipes.sv","librarian.sv","library_lab.sv","library.cpp","demo.cpp")]
    return [json.loads(row) for row in execute("library_lab",files).splitlines()]

if __name__=="__main__":
    target=Path(sys.argv[1])
    if target.exists():raise SystemExit("Use a fresh output path")
    result=clock()
    with target.open("x",encoding="utf8") as f:json.dump(result,f,indent=1)
    for row in result:print(row["mail"],row["local"],row["pins"],row["events"])
