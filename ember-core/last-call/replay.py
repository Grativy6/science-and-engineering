"""Standard-library review with optional fresh hardware builds in scratch."""
from page import HOME, REC, collect, read, need, render
from pathlib import Path
import argparse, tempfile, subprocess as sp, sys, shutil

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtl",action="store_true",help="compile and exercise both pairs of readers")
    parser.add_argument("--proof",action="store_true",help="check the guard and both intentionally incorrect circuits")
    parser.add_argument("--liberty",type=Path,help="also rebuild the guard mapping and the timing probes")
    args=parser.parse_args()
    recorded=collect()
    need(render(recorded)==read(HOME/"Last-Call.html"),"viewer mismatch")
    print("PASS recorded inputs, reports, decisions and offline viewer",flush=True)
    if not (args.rtl or args.proof or args.liberty):return
    with tempfile.TemporaryDirectory(prefix="last-call-") as work:
        base=Path(work)
        def build(name,output,*params):
            sp.run([sys.executable,"-B",HOME/name,base/output,*params],check=True,cwd=HOME)
        if args.rtl:build("run.py","sweep")
        if args.liberty:
            lib=args.liberty.resolve()
            build("prove.py","proof",lib)
            build("aperture.py","rise",lib)
        elif args.proof:build("prove.py","proof")
        for f in REC.rglob("*"):
            if not f.is_file():continue
            dst=base/f.relative_to(REC)
            if not dst.exists():
                if args.rtl and f.parent.name=="sweep":raise ValueError(f.name)
                if args.liberty:need("sweep" in f.parts,f.name)
                if args.proof and f.suffix==".txt" and f.parent.name=="proof":raise ValueError(f.name)
                dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(f,dst)
            elif f.parent.name=="sweep" and f.suffix==".txt":
                need(read(f)==read(dst),f.name)
        need(collect(base)==recorded,"rebuilt outcomes differ")
        print("PASS requested builds against retained results")
if __name__=="__main__":main()
