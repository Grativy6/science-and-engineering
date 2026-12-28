"""Cold-start all three general reservation prefixes, through attempted permission."""
from guide import old,sys,json,tempfile,Path,HERE,sources,need
import subprocess,time

paths=json.loads(Path(sys.argv[1]).read_bytes())[1]["paths"]
with tempfile.TemporaryDirectory(prefix="eight-gaps-") as t:
    root=Path(t)
    files=sources(33,root/"source")+[HERE/"gaps.cpp"]
    unit=old.build(root,33,"first_light",list(map(str,files)))
    start=time.monotonic()
    data=[]
    for bounds in paths:
        if bounds["first"]==bounds["live"]:continue
        data.append(json.loads(subprocess.check_output([unit],input=f"{bounds['first']} {bounds['live']}\n",
                                                    cwd=root,text=True,timeout=1300)))
    need([d["count"] for d in data]==[4608,3840,3328],"not all IDs")
    print("PASS",data,"elapsed",round(time.monotonic()-start,2))
if len(sys.argv)==3:
    with open(sys.argv[2],"x",encoding="utf8") as out:
        json.dump(data,out,indent=1)
