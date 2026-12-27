"""Restart marks are design choices. Generate the corresponding word limits offline."""
from pathlib import Path
import subprocess,sys,tempfile,json
from functools import lru_cache
HERE=Path(__file__).resolve().parent

# Packed work marks only in this builder. 2 = mask, 3 = (minimum, period),
# 4 = (first and last tray capacities), 5 = (crate width, capacity mask).
MARKS={32: [100000,200100,301004,301042,302004,302140,303084,304140,412000,445000,457000,501001,503030,504031,504123,506028],
       33: [100000,301014,301105,302028,303006,303105,304420,412000,446000,467000,502060,503096,504096,505085,506001,506080]}

@lru_cache(None)
def layout():
    with tempfile.TemporaryDirectory(prefix="sixteen-layout-") as tmp:
        unit=Path(tmp)/"ranges"
        subprocess.run(["g++","-O2","-std=c++17","-I",HERE.parent/"no-catalog",
                        HERE/"layout.cpp","-o",unit],check=True,timeout=90)
        values=" ".join(str(n) for b in (32,33) for n in MARKS[b])
        return json.loads(subprocess.check_output([unit],input=values,text=True,timeout=100))


if __name__=="__main__":
    print(layout())
