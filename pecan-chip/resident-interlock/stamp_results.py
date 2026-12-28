"""Audit the one- and three-tick claims, compose the offline replay."""
from pathlib import Path
import json,subprocess as sp,sys,tempfile,hashlib
from stamp_root import HERE,BASE,EXTRA,ROOT,generate,need
from stamp_run import CONFIG,parse
from stamp_check import tasks
from stamp_price import codebook
from review_results import text,get,TOOLS
def check(root=ROOT):
    p=get(root/"proof/proof.json");s=get(root/"wave/cases.json");c=get(root/"size.json")
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for f in BASE+EXTRA+[HERE/"stamp_test.sv",HERE/"stamp_proof.sv"]:(d/f.name).write_bytes(f.read_bytes())
        generate(d)
        for z in (p,s,c):
            for key,pin in z["inputs"].items():
                a=text(d/key)
                if key=="timed_reader.sv" and z is c:
                    a=a.replace("output wire sample_ok,","").replace("wire [5:0] seen;","wire [5:0] seen; wire sample_ok;")
                need(hashlib.sha256(a.encode()).hexdigest()==pin,key)
    for obj,(k,m,test,i,prove) in zip(p["checks"],tasks(),strict=True):
        name=f"k{k}-m{m}-t{test}-{i}"
        need(obj["name"]==name,name)
        log=text(root/"proof"/(name+".txt"))
        if prove:need("Property proved" in log and "Status = 1" in log and obj["frame"] is None,name)
        else:need("Status = 0" in log and f"asserted in frame {obj['frame']}" in log,name)
    data={};n=both=0
    for name,(k,m,b) in CONFIG.items():
        result=parse(text(root/"wave"/(name+".txt")),name)
        need(s["data"][name]==result,name)
        n+=result["counts"].get("trials",0);both+=result["counts"].get("both",0)
        data[name]=dict(k=k,width=4 if m==1 else k+4,stories=result["stories"],cost=[])
    need((n,both)==(11424,6888),"counts")
    need(c["abc"]==p["abc"] and c["book"]==[codebook(1),codebook(2)],"pins")
    for z in c["costs"]:
        name=z["name"];k,m,raw=CONFIG[name]
        resets=z["rx"]["cones"]["resets"]
        need(resets.get("packet",0)==2*raw and resets["owner_live"]==2 and resets["panel_ok"]==2,name)
        need(z["tx"]["ff"]==k and z["rx"]["ff"]==46+k and z["both"]["ff"]==46+2*k,name)
        for key,val in z["both"].items():need(val==round(z["tx"][key]+z["rx"][key],3),key)
        need(z["reverse"]==bool(data[name]["cost"]),"order")
        data[name]["cost"].append(z["both"])
    need(all(len(v["cost"])==(0 if name=="ignore" else 2) for name,v in data.items()),"price")
    print("PASS 11,424 date trials including 6,888 combined faults, 60 histories with 6 modeled reloads")
    print("PASS 6 sampled invariants, 12 positive routes, 3 formal controls, 10 memory and reset cone audits")
    return data
def rebuild():
    with tempfile.TemporaryDirectory(prefix="stamp-replay-") as td:
        d=Path(td)
        for task,target in (("stamp_check","proof"),("stamp_run","wave"),("stamp_price","size.json")):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(task+".py"),d/target],
                timeout=155,cwd=HERE,check=True)
        need(check(d)==check(),"changed details")
        for n in ("proof/proof.json","wave/cases.json","size.json"):
            need(get(d/n)==get(ROOT/n),n)
        print("PASS clean rebuild including AIG pins, packets, durations, cuts and gate audits")
def page():
    src=text(HERE/"stamp.in")
    base=text(HERE/"wire.in")
    for name in ("style","nav"):
        block=base[base.index("<"+name):base.index("</"+name+">")+len(name)+3]
        src=src.replace("__"+name.upper()+"__",block)
    need(src.count("__DATA__")==1,"data")
    return src.replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("stamp_results.py [--all | --write]")
    html=page();f=HERE/"This-Sample.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
