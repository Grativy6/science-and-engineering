"""Run round primary clock rates on a retained two-edge design."""
from pathlib import Path
import sys,json,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import timing
def rates(root,bits,dest,extra=False):
    d=root/f"{bits}x2-plain"
    if not extra:dest.mkdir(parents=True,exist_ok=False)
    more={32:(23.8,23.9),33:(23.8,24.2,24.3)}
    for mhz in more[bits] if extra else (23,24,25):
        tag=f"mhz{mhz}"
        p=round(1000/mhz,6)
        run=d/tag
        run.mkdir()
        (run/"margin.v").hardlink_to(d/"margin.v")
        r=timing.time_net(root,run/"margin.v",2,p,"margin",True,False,True)
        script=(run/"margin.tcl").read_text()
        for test in ("hold","setup"):
            timing.require("set_clock_uncertainty -"+test+" 0.050" in script,"margin")
        timing.require(not r["slew_fails"] and r["min"]["slack"]>0,"minimum path or transition")
        for ext in [".rpt",".tcl",".json"]:shutil.copyfile(run/("margin"+ext),dest/(tag+ext))
if __name__=="__main__":
    rates(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]),"--extra" in sys.argv)
