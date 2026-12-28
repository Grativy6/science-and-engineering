"""Verify recorded feedback traces or replay everything on Linux in a fresh workspace."""
import json,sys,subprocess as sp,tempfile
from pathlib import Path
from wire_check import HERE,BASE,EXTRA,LABEL,WIDTH,SHIFT,sha,tap,need
from wire_price import signatures,receiver
from wire_run import verify,wire,receive
from review_results import get,text,TOOLS
ROOT=SHIFT/"feedback-01"

def check(base=ROOT):
    report=get(base/"signals/results.json")
    formal=get(base/"proof1/proof.json")
    price=get(base/"mapped.json")
    pins={p.name:sha(p) for p in BASE+EXTRA+[HERE/n for n in
           ("roles.sv","review_sources.py","wire_proof.sv","wire_sweep.sv")]}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        tap(d)
        (d/"review.sv").write_bytes((HERE/"review.sv").read_bytes())
        receiver(d)
        for n in ("roles_tap.sv","controller.sv"):
            from hashlib import sha256
            pins[n]=sha256(text(d/n).encode()).hexdigest()
    need(pins["roles_tap.sv"]==formal["tap"],"writer tap")
    for rec in (report,formal,price):
        for n,pin in rec["inputs"].items():need(pin==pins[n],n)
    need(price["signatures"]==signatures(),"different decision histories")
    need(price["abc"]==formal["abc"],"mapper pin")
    need(len(price["costs"])==10,"size rows")
    size={n:[] for n in LABEL}
    for ix,row in enumerate(price["costs"]):
        m=ix%5
        need(row["link"]==LABEL[m] and row["reversed"]==(ix>=5) and row["width"]==WIDTH[m],"build")
        need(row["total"]["ff"]==46 and not row["tx"]["ff"],"sequential logic")
        for key,amount in row["total"].items():
            need(round(row["tx"][key]+row["rx"][key],3)==amount,key)
        size[LABEL[m]].append(row["total"])
    expect={(k,t,0) for k in (3,4) for t in (0,1,3,5)}|{(k,4,i) for k in (3,4) for i in range(6)}|{(k,2,0) for k in range(3)}
    for z in formal["checks"]:
        k,t,i=z["code"],z["test"],z["lane"]
        expect.remove((k,t,i))
        log=text(base/"proof1"/f"{LABEL[k]}-{t}-{i}.txt")
        if t<2:
            need("Status = 1" in log and "Property proved" in log and z["frame"] is None,"proof")
        else:need("Status = 0" in log and f"asserted in frame {z['frame']}" in log,"witness")
    need(not expect,expect)
    views={}
    for m,n in enumerate(LABEL):
        record=report["cases"][n]
        parsed=verify(text(base/"signals"/(n+".txt")),m)
        need(all(record[key]==parsed[key] for key in parsed),n)
        if m:
            direct=text(base/"signals"/(n+"-transient.txt"))
            last=next(list(map(int,l.split()[1:])) for l in direct.splitlines() if l.startswith("end "))
            need("transient 4 4 " in direct and last==record["raw_end"] and last[-5:]==[1,1,0,0,0],n)
        for stem,z in parsed["traces"].items():
            step,lights,mask,delay=map(int,stem.split("/"))
            for j,row in enumerate(z["rows"]):
                surface,old,f,src,rx,ok,show,seen,press=row[:9]
                need(press==(j==3) and surface==(lights if j==step else int(j>=2)),"card")
                need(old==(j==step and delay) and f==(mask if j==step else 0),"fault")
                value=z["rows"][j-1][0] if old else surface
                need(wire(m,value,show)==src and rx==src^f and receive(m,rx,show)==(seen,ok),"packet")
            need(z["write"]==z["confirm"] and z["effect"]<=z["write"],"retirement")
        views[n]=dict(width=WIDTH[m],traces=parsed["traces"],counts=parsed["counts"],size=size[n])
    need(sum(x["counts"]["faults"]+x["counts"]["nominal"] for x in views.values())==61824,"trials")
    print("PASS 61,824 paired runs and",sum(len(x["traces"]) for x in views.values()),"selectable eight-sample histories")
    print("PASS 4 sampled proofs, 12 positive routes, 7 negative controls, 4 asynchronous contrasts, 10 endpoint mappings")
    return views

def rebuild():
    with tempfile.TemporaryDirectory(prefix="feedback-replay-") as td:
        d=Path(td)
        for task,target in (("wire_check","proof1"),("wire_run","signals"),("wire_price","mapped.json")):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(task+".py"),d/target],
                timeout=180,cwd=HERE,check=True)
        need(check(d)==check(),"changed traces")
        for n in ("proof1/proof.json","mapped.json","signals/results.json"):
            need(get(d/n)==get(ROOT/n),n)
        print("PASS clean rebuild including source pins, AIGs, decisions and gate counts")

def page():
    template=text(HERE/"wire.in")
    need(template.count("__DATA__")==1,"template")
    return template.replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("wire_results.py [--all | --write]")
    html=page();f=HERE/"Feedback.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
