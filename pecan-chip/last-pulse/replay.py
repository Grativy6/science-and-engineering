"""Check the page, recorded logic and optional fresh Linux builds."""
from pathlib import Path
import json,hashlib,sys,tempfile,subprocess as sp
import reserve
HOME=Path(__file__).resolve().parent
REC=HOME/"evidence"
FINAL=REC/"final"
def get(p):return json.loads(p.read_bytes())
def read(p):return p.read_text(encoding="utf8")
def need(v,x):
    if not v:raise ValueError(x)
def check():
    log=read(FINAL/"pins.txt").splitlines()
    data=reserve.compute(log)
    need(data==get(FINAL/"reserve.json"),"sizing drift")
    scenes=[list(map(int,x.split()[1:])) for x in log if x.startswith("scene ")]
    need(scenes==[[0,1,1,2,5122,34],[1,1,0,1,5122,17],[2,1,0,4,5122,68],
                  [3,0,0,0,5121,0],[4,0,0,0,5121,0],[5,1,0,0,5122,0]],scenes)
    need([x for x in log if not x.startswith(('scene ','wire ','bench.sv:'))]==[
        "tag_cases 8192 accepted 1","device_cases 256 load_cases 256","late_denials 21",
        "main_cuts 4 invalid_source_and_commit 3","writer_cuts 264","isolated_finishes 3 paired_checks 206395"],"bench coverage")
    need(log[:log.index("scene 0 1 1 2 5122 34")]==read(REC/"test/pins.txt").splitlines()[:-2],"reference traces")
    audit=get(FINAL/"audit.json")
    for name,digest in audit["inputs"].items():
        src=HOME/name
        if name=="seat_reader.sv":src=HOME.parent/"save-my-seat"/name
        if name=="receipt.sv":src=HOME.parents[1]/"ember-core/why-it-closed"/name
        need(hashlib.sha256(read(src).encode('utf8')).hexdigest()==digest,name)
    for name in ("identity","equivalent","reconstruct","unbound"):
        text=read(FINAL/(name+".txt"))
        need(("model found: FAIL!" if name=="unbound" else "no model found: SUCCESS!") in text,name)
    need(all("hold_ok" not in audit["cones"][k] for k in ["ready","wr","wdata","blink","event_out"]),"feedback")
    data["scenes"]=scenes
    data["cost"]=audit["estimates"]
    data["old"]=get(REC/"test/audit.json")["estimates"]
    need(data["old"]["pin_gate"]["registers"]-data["cost"]["pin_gate"]["registers"]==13,"registers")
    print("PASS six fixtures, interface checks, original traces and all four symbolic tests")
    print("PASS",data["threshold"],data["crosschecks"],"cross-checks",data["cut_points"],"cut-time sweeps")
    return data
if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rtl",action="store_true",help="Recompile the paired bench and repeat the SAT checks")
    cli.add_argument("--liberty",type=Path,help="Also map the circuits with the pinned cell library")
    args=cli.parse_args()
    if args.rtl or args.liberty:
        import test_logic
        with tempfile.TemporaryDirectory(prefix="pulse-") as t:
            d=Path(t)/"build"
            test_logic.run(d,args.liberty)
            audit=get(d/"audit.json")
            need(audit["cones"]==get(FINAL/"audit.json")["cones"],"connections")
            need(read(d/"pins.txt").splitlines()[:-1]==read(FINAL/"pins.txt").splitlines()[:-1],"waveforms")
            if args.liberty:need(audit["estimates"]==get(FINAL/"audit.json")["estimates"],"mapping")
        print("PASS fresh circuit and comparison")
    data=check()
    page=read(HOME/"player.html.in").replace("__LAB__",json.dumps(data,separators=(",",":"),ensure_ascii=True))
    need(read(HOME/"Last-Pulse.html")==page,"page drift")
    print("PASS Last Pulse")
