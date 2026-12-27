"""Generate and verify examples using the production arithmetic reader only."""
import json
import sys
from pathlib import Path
import tempfile
import subprocess as sp
HERE=Path(__file__).resolve().parent

CASES=[
    ("Three trays",17,6,[(3*k-1,k) for k in range(2,8)],"These six inventories all needed three trays with one space to spare. Add two peaches. The tray counts still agree but the packing plans split."),
    ("Two neighbors",17,2,[(17,2),(18,2)],"A listener already knows the capacity and that nine trays were needed. Add one. The same two possibilities now straddle a tray boundary."),
    ("Two dates",6,7,[(6,6),(6,7),(7,7)],"One delivery left three plausible histories. The report can still give a safe crate count even when some other answers are held."),
    ("Same mass",99,1,[(99,1),(115,3),(119,5)],"All three inventories weigh exactly 18,810 g with trays. Move by one and see whether they still do."),
    ("Twin A",6,7,[(k-1,k) for k in range(1,8)],"Both twins agree on all seven questions at the start. Add one peach and compare their packing replies."),
    ("Twin B",6,7,[(0,4),(2,5),(4,6),(6,7)],"The same starting stock, capacity and limits as Twin A. Add one peach. A future disagreement makes different saved numbers necessary."),
    ("Tray window",6,2,[(5,2),(6,2),(14,5)],"Three different counts agree on three trays. A second common tray count is possible only when all the tray intervals overlap."),
    ("Crate",1,1,[(1,1),(2,1),(2,2)],"The tray counts never agree, but one crate billed at one kilogram is still safe. The spare count agrees only on some steps."),
    ("Quiet",11,2,[(0,1),(11,2),(20,2)],"This listener cannot receive an exact answer on any legal step. The owner still needs the stock and the reader must preserve both movement limits."),
    ("Remainder",9,3,[(9,3),(12,3)],"Both counts always leave the same spare spaces. The count itself remains hidden."),
    ("Extra bit",1,2,[(0,1),(14,1),(1,2),(6,7)],"This valid prior falls outside the four-byte specialization. Add one peach. The spare-place answer comes back without any new information about which inventory is real.")
]


def line(n,k,worlds):
    return "".join(f"{x} {c}\n" for x,c in [(n,k)]+worlds)


def fixture():
    result=[]
    with tempfile.TemporaryDirectory(prefix="cold-code-") as tmp:
        exe=Path(tmp)/"owner"
        sp.run(["g++","-std=c++17","-O3","-fno-jump-tables","-Wall","-Wextra","-Werror",HERE/"owner.cpp","-o",exe],check=True)
        for name,n,k,worlds,note in CASES:
            entry=dict(name=name,n=n,k=k,items=worlds,note=note)
            for bits in (32,33):
                p=sp.run([exe,str(bits),"--log","+1","power","-1"],input=line(n,k,worlds),
                         text=True,stdout=sp.PIPE,stderr=sp.PIPE,timeout=12)
                if bits==32 and name=="Extra bit":
                    if not p.returncode or "outside 32-bit domain" not in p.stderr:raise ValueError(p.stderr)
                    continue
                if p.returncode:raise ValueError((name,p.stderr))
                a,b,c,d=map(json.loads,p.stdout.splitlines())
                if a!=d or b!=c or a["stock"]!=n or a["capacity"]!=k:raise ValueError(name)
                entry[str(bits)]=a["id"]
                entry["mode"]=a["mode"]
            result.append(entry)
    return result


if __name__=="__main__":
    cases=fixture()
    for c in cases:print(c["name"],c["mode"],c.get("32"),c["33"])
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(cases,f,indent=1)
