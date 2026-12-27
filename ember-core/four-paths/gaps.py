"""Cold-start each of the reserved general positions at the fork."""
from paths import old,sys,json,tempfile,Path,HERE,sources,need
import subprocess,time

bounds=json.loads(Path(sys.argv[1]).read_bytes())[1]["paths"][2]
with tempfile.TemporaryDirectory(prefix="fork-quiet-") as t:
    root=Path(t)
    files=sources(33,root/"source")+[HERE/"gaps.cpp"]
    unit=old.build(root,33,"first_light",list(map(str,files)))
    start=time.monotonic()
    data=json.loads(subprocess.check_output([unit],input=f"{bounds['first']} {bounds['live']}\n",
                                            cwd=root,text=True,timeout=1300))
    need(data["count"]==4608,"not all IDs")
    print("PASS",data,"elapsed",round(time.monotonic()-start,2))
if len(sys.argv)==3:
    with open(sys.argv[2],"x",encoding="utf8") as f:
        json.dump(data,f,indent=1)
