"""Offline verifier. Generated fixtures are never consulted at reader boot."""
from pathlib import Path
import sys,json,struct,subprocess as sp,tempfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"every-safe-answer"))
from catalog import collect,curve
from compact import require


def run(cmd,wd,timeout=300):
    r=sp.run(cmd,cwd=wd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=timeout)
    if r.returncode:raise RuntimeError(r.stdout[-1400:])
    return r.stdout


def fixtures(tmp):
    templates,stats=collect()
    with (tmp/"old.bin").open("xb") as f:
        for (rows,flag),members in templates.items():
            n=len(members)
            f.write(bytes(x for pair in rows for x in pair))
            f.write(struct.pack("<BH",flag,n))
            f.write(bytes(x for item in sorted(members) for x in item))
            f.write(curve((rows,flag)))
    return len(templates)


def build(tmp,src,exe):
    return run(["g++","-std=c++17","-O3","-Wall","-Wextra","-Werror","-fno-jump-tables",
                str(HERE/src),"-o",str(tmp/exe)],tmp)


def audit(tmp):
    build(tmp,"sweep.cpp","check")
    require(fixtures(tmp)==25644,"prior shape count")
    result=json.loads(run([str(tmp/"check")],tmp))
    require(result["inputs"]==27160747 and result["exact"]+result["holds"]==7*result["inputs"],"queries")
    require(result["moves"]==6*result["inputs"] and result["positions32"]<2**32,"moves or limit")
    require(result["unlisted_rejected"] and 2**32<result["positions"]<2**33,"broad format")
    print("PASS",result,flush=True)
    return result

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="arithmetic-bench-") as wd:
        out=audit(Path(wd))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(out,f,indent=1)
