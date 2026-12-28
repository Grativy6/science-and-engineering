"""Verify the job reader and annotate matched traces. No data from another room."""
import hashlib,json,subprocess as sp,sys,tempfile
from pathlib import Path
from review_results import get,text,TOOLS
from job_root import HERE,ROOT,emit,need,NAMES,lower
from job_check import tasks
from job_run import score
from job_price import fingerprint
def paired_rows(path):
    # Keep route, intervention, placement and helper suggestion fixed.
    left={};right={}
    for row in text(path).splitlines():
        if not row.startswith("test "):continue
        i,j,t,c,edge,h,was,now,y,w,a,q=map(int,row.split()[1:])
        (left if j==1 else right)[i,t,c,edge,h]=(y,a)
    need(left.keys()==right.keys() and len(left)==2592,"matching")
    votes=effects=0
    for key,(v1,r1) in left.items():
        v2,r2=right[key];i,t,c,edge,h=key
        changed=c in (1,2)
        need((v1!=v2)==(changed and t<7) and (r1!=r2)==(changed and t<9),key)
        votes+=int(v1!=v2);effects+=int(r1!=r2)
    need((votes,effects)==(864,1152),"timing distinction")
    return len(left),votes,effects

def check(root=ROOT):
    p=get(root/"proof/proof.json");t=get(root/"trial/trials.json");g=get(root/"build/size.json")
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=emit(d)
        def digest(path):return hashlib.sha256(text(path).encode()).hexdigest()
        pins={n:digest(d/n) for n in files}
    for record,ext in ((p,["job_proof.sv"]),(t,["job_test.sv"]),(g,[])):
        need(record["inputs"]==dict(pins,**{n:digest(HERE/n) for n in ext}),"generated circuit")
    need(p["abc"]==g["abc"] and g["bound"]==lower(),"mapper or lower bound")
    for a,(m,test,lane,prove) in zip(p["checks"],tasks(),strict=True):
        name=f"{NAMES[m]}-{test}-{lane}"
        need(name==a["name"],name)
        report=text(root/"proof"/(name+".txt"))
        if prove:need("Status = 1" in report and "Property proved" in report and a["frame"] is None,name)
        else:need("Status = 0" in report and f"asserted in frame {a['frame']}" in report,name)
    totals={};views={}
    for mode,name in enumerate(NAMES):
        z=score(text(root/"trial"/(name+".txt")),mode)
        need(z==t["data"][name],name)
        totals[name]=z["counts"]
        # Tick, local bind, cancellation, assigned name before and after,
        # button, acceptance, journal write, effect, helper, armed status.
        views[name]={k:[[r[c] for c in (0,2,6,7,9,14,15,17,18,20,10)] for r in v["rows"]]
                     for k,v in z["stories"].items()}
    need(totals["packed"]==totals["back"]==totals["local"],"well-bound controls")
    for route in range(6):
        for j in (1,2):
            for c in (1,2):
                k=f"{route}/{j}/{c}"
                result=t["data"]["local"]["stories"][k]
                need(result["effect"]==((c!=j)<<route),"name flip")
                need(t["data"]["helper"]["stories"][k]["effect"]==((c==j)<<route),"forged answer")
            for name in ("local","packed"):
                z=t["data"][name]["stories"][f"{route}/{j}/4"]
                need(z["effect"]==((name=="packed")<<route),"cancel before binding")
    sizes={}
    for z in g["rows"]:
        name=z["name"];top=z["top"];kind=top+name
        saved=sizes.setdefault(kind,[])
        need(len(saved)==int(z["reversed"]),"orders")
        need(z["count"]["ff"]==3-(name=="packed")+46*(top=="job_gate"),"width")
        if top=="job_gate":
            need(fingerprint(text(root/"trial"/(name+".txt")))==z["transcript"],"gate transcript")
        saved.append(z["count"])
    need(len(sizes)==4 and all(len(x)==2 for x in sizes.values()),"cost rows")
    paired_rows(root/"trial/local.txt")
    print("PASS 31,104 well-bound trials, 1,080 guided histories and 2,592 fixed-hint local pairs")
    print("PASS four mapped transcripts, eight cell counts, 24 two-bit encodings, 2 clock-aware proofs, 11 witnesses")
    return dict(views=views,totals=totals,sizes=sizes)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="job-replay-") as td:
        d=Path(td)
        for task,target in (("job_check","proof"),("job_run","trial"),("job_price","build")):
            args=[d/"trial"] if task=="job_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(task+".py"),d/target,*args],
                timeout=178,cwd=HERE,check=True)
        need(check(d)==check(),"curated data")
        for n in ("proof/proof.json","trial/trials.json","build/size.json"):
            need(get(d/n)==get(ROOT/n),n)
        print("PASS fresh build, compiled traces, AIGs and mapped gates")
def page():
    src=text(HERE/"job.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("job_results.py [--all | --write]")
    html=page();f=HERE/"Job-and-Lunch.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
