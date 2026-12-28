"""Run the cell timing study on one synthesized variant. No design inputs change."""
from pathlib import Path
import os,sys
import timing,fanout,hold,margin
def analyze(root,b,r):
    d=root/f"{b}x{r}-plain"
    stage=lambda file,name,period,pairs:timing.time_net(root,d/file,r,period,name,pairs,True,True)
    stage("direct.v","raw",256.0,False)
    fanout.build(root,b,r)
    stage("tuned.v","sweep",256.0,True)
    hold.build(root,b,r)
    stage("buffered.v","guard",float(50*r),False)
    if __name__=="__main__" and len(sys.argv)>4 and sys.argv[4]=="steps":
        return
    margin.run(root,b,r)

if __name__=="__main__":
    analyze(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
