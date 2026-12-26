"""Compare both combinational modules to all reachable Python transitions."""
from pathlib import Path
import tempfile
import subprocess as sp
import witness as w

base=Path(__file__).resolve().parent


def encode(s):
    return [s.panel, ("idle","seal","ready").index(s.gate),s.seal,
            ("idle","sample","logic","write","verify").index(s.observer),s.proof]


def job(item):
    s,n,event,raw,t,m=item
    row=encode(s)+[w.EVENTS.index(event),raw if raw is not None else -1]+encode(t)+[m-n]
    return " ".join(map(str,row))+"\n"


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="optical-") as d:
        (Path(d)/"rows.txt").write_text("".join(map(job,w.tests())),encoding="ascii")
        sp.run(["iverilog","-g2012","-Wall","-s","compare","-o","sim",
                base/"witness.sv",base/"compare.sv"],cwd=d,check=True,timeout=30)
        sp.run(["vvp","sim"],cwd=d,check=True,timeout=30)
