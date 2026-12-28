"""Test at 6 MHz and the prior eight-step break-even rate."""
import sys, json, os
from pathlib import Path
import timing
def run(root,bits):
    d=root/f"{bits}x8-plain"
    study=Path(__file__).resolve().parent.parent/"short-circuit/results.json"
    before=json.loads(study.read_bytes())[bits-32]
    old=before["rows"][before["best"]]["model"]["us"]
    turns=224 if bits==32 else 221
    for name,ns in (("six",1000/6),("tie",1000*old/turns)):
        job=d/name
        job.mkdir()
        net=job/"margin.v"
        net.hardlink_to(d/"margin.v")
        report=timing.time_net(root,net,8,round(ns,6),"margin",False,False,True)
        timing.require(report["min"]["slack"]>0 and report["slew_fails"]==0,"short path")
if __name__=="__main__":run(Path(sys.argv[1]),int(sys.argv[2]))
