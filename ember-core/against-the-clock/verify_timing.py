"""Check published evidence, or perform an optional fresh cell-mapping run."""
import argparse,sys,json,subprocess as sp,tempfile
from pathlib import Path
import audit,page

HERE=Path(__file__).resolve().parent

def run(*cmd):
    sp.run([sys.executable,"-B",*cmd],check=True,cwd=HERE)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--liberty",type=Path,help="Rebuild using this copy of the pinned research library")
    cli.add_argument("--out",type=Path,help="New output folder for a rebuild")
    a=cli.parse_args()
    if bool(a.liberty)!=bool(a.out):cli.error("Use --liberty and --out together")
    expected=json.loads((HERE/"results.json").read_bytes())
    if audit.calculate()!=expected:raise ValueError("timing evidence")
    if page.render()!=(HERE/"Against-the-Clock.html").read_text(encoding="utf8"):raise ValueError("viewer")
    print("PASS published reports and viewer")
    if a.liberty:
        root=a.out.resolve()
        run("prepare.py","setup",root,a.liberty.resolve())
        run("check_edges.py",root,root/"clock-check.json")
        for bits in (32,33):
            for rate in (2,4):
                for stage in ("prepare.py","direct.py","analyze.py","logic.py"):
                    args=["prepare"] if stage=="prepare.py" else []
                    run(stage,*args,root,str(bits),str(rate))
                trial=root/f"{bits}x{rate}-plain"
                result=json.loads((trial/"margin.json").read_bytes())
                if result["slew_fails"] or result["min"]["slack"]<0:raise ValueError("timing check")
                print("REBUILT",bits,rate,1000/result["required"],"MHz",flush=True)
        run("verify_div.py",root,root/"divider.json")
        run("retain.py",root,root/"reports")

if __name__=="__main__":
    main()
