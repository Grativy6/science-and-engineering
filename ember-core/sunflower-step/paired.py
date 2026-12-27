"""Two owner pairs. Compare all recipient observations plus read-only schedule pins."""
from exact import old,sources,sys,json,Path,HERE,tempfile

with tempfile.TemporaryDirectory(prefix="petal-pair-") as td:
    tmp=Path(td)
    files=sources("exact",tmp/"src")+[old.PREV/f for f in old.EARLIER]+[HERE/"paired.cpp"]
    unit=old.build(tmp,33,"first_light",list(map(str,files)))
    data=json.loads(old.run(tmp,unit))
    print("PASS",data)
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
