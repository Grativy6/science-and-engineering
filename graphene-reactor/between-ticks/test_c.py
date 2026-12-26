"""Low-footprint Linux replay. Never contacts a physical device."""
from pathlib import Path
from itertools import product
import csv
import math
import subprocess
import sys
import tempfile

here=Path(__file__).resolve().parent
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1]/"one-clock")]
from check_reachable import TABLE


def raw(t,d,s):
    unit=lambda edge: -math.expm1(-5*max(0,t-d-edge))
    return s*(unit(0)-unit(.35))+(2-2*s)*(unit(.0875)-unit(.2625))


def feed():
    with (here/"conflicts.csv").open() as src:
        for row in csv.DictReader(src):
            for name in ("M","E"):
                yield int(row[name+"_first"]),int(row["common_second"]),int(name=="M")
    for i in range(9):
        T=.1438844+i*.0000042/8
        for d in [k*.001 for k in range(81)]+[T-.0875,2*T-.2625,.078836241]:
            for rate in (.8,1.2):
                first,second=raw(T,d,rate),raw(2*T,d,rate)
                for a,b in product((-.053,0,.053),repeat=2):
                    yield round((first+a)*2**22),round((second+b)*2**23),int(rate==.8)


with tempfile.TemporaryDirectory(prefix="reach-") as tmp:
    binary=Path(tmp)/"compare"
    subprocess.run(["cc","-std=c11","-O1","-Wall","-Wextra","-Werror",
                    str(here/"check.c"),"-o",str(binary)],check=True,timeout=20)
    with subprocess.Popen([str(binary)],stdin=subprocess.PIPE,text=True) as p:
        for row in TABLE:
            print(*row,file=p.stdin)
        for count,row in enumerate(feed(),1):
            print(*row,file=p.stdin)
        p.stdin.close()
        if p.wait(timeout=10) or count!=420+9*84*2*9:
            raise ArithmeticError("mismatch")
    print("420 conflict rows, 13608 separate controls including rate boundaries.")
