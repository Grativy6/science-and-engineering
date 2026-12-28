"""Small positive and negative controls for the clock constraints."""
from pathlib import Path
import sys,json
from timing import time_net,require
root=Path(sys.argv[1])
reports=[]
for label,period in (("check10",10.0),("slower",0.52),("faster",0.48)):
    v=time_net(root,root/"four.v",4,period,label,True,False,False,True)
    p=v["paths"]
    phases=["Irise","Qrise","Ifall","Qfall"]
    pairs={(x["launch"],x["capture"]) for x in p}
    require(pairs==set(zip(phases,phases[1:]+phases[:1])),"wrong edge enumeration")
    require(all(x["fraction"]==0.25 for x in p),"wrong spacing")
    require((period>0.5)==(v["max"]["slack"]>0),"wrong slack sign")
    require(abs(v["required"]-0.500204)<0.00002,"inconsistent period")
    require(v["min"]["slack"]>0 and v["warnings"]==0,"timing control")
    reports.append(v)
with open(sys.argv[2],"x") as out:json.dump(reports,out,indent=1)
