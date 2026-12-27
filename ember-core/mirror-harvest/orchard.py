"""Check representative seven-capacity owners and the boundary across two ties."""
from harvest import sources,old,json,sys,Path,HERE,read,need,tempfile

with tempfile.TemporaryDirectory(prefix="mirror-peaches-") as tmp:
    root=Path(tmp)
    files=sources(root/"source")+[old.PREV/f for f in old.EARLIER]
    driver=root/"source"/"orchard.cpp"
    prefix=read(old.PREV/"wake.cpp")
    need(prefix.count("int main(){")==1,"driver")
    driver.write_text(prefix.split("int main(){")[0]+read(HERE/"orchard.cpp"),encoding="utf8")
    unit=old.build(root,32,"first_light",list(map(str,files+[driver])))
    data=json.loads(old.run(root,unit))
    need([v["phase"] for v in data["rows"] if not v["span"]]==[40,41],"tie layout")
    print("PASS 40 one-tray approvals, two ties, both adjacent words",data["seam"])
if len(sys.argv)==2:
    with open(sys.argv[1],"x",encoding="utf8") as out:
        json.dump(data,out,indent=1)
