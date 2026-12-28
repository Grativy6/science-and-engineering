"""Reconstruct the two views from Icarus observations and verify all records."""
from echo_build import HERE,SHIFT,need,sha
from scope_build import NAMES,SOURCES
from pathlib import Path
import json,sys,tempfile,subprocess as sp
BASE=SHIFT/"scope-01"
TRIALS=BASE/"test1"
SIZE=BASE/"size1"
TOOLS=HERE.parent/"resident-interlock"/"invoke.py"
def text(f):return f.read_text(encoding="utf8")
def read(f):return json.loads(f.read_bytes())
def verify(t=TRIALS,d=SIZE):
    record=read(t/"record.json");data=read(t/"frames.json")
    for f in SOURCES+[HERE/"scope_test.sv",HERE/"scope_proof.sv"]:
        need(sha(f)==record["sources"][f.name],f)
    for i,key in enumerate(NAMES):
        lines=text(t/f"sim-{i}.txt").splitlines()
        samples=[list(map(int,l.split()[1:])) for l in lines if l.startswith("sample ")]
        outs=[list(map(int,l.split()[1:])) for l in lines if l.startswith("out ")]
        need(len(samples)==138 and len(outs)==23,"trial count")
        if not i:need(lines[-5:-2]==["admissions 4096 positive 32","timed 768 positive 512","controls 56"],"coverage")
        for j,z in enumerate(data[key]):
            need(outs[j]==[i,j,z["proposal"],z["writes"],z["effects"]],"summary")
            for k,f in enumerate(z["frames"]):
                need(samples[6*j+k]==[i,j,k]+f,"sample")
                if i:
                    ref=data["exact"][j]["frames"][k]
                    need(f[:8]==ref[:8] and f[14:]==ref[14:],"unmatched stimulus")
    need(len(record["formal"])==11,"formal record")
    for name,r in record["formal"].items():
        result=text(t/f"{name}.txt")
        if name in ("paired","monitor"):
            need("Property proved." in result and "Status = 1" in result and r["frame"] is None,name)
        else:need(f"asserted in frame {r['frame']}" in result and "Status = 0" in result,name)
    sizes=read(d/"results.json")
    need(len(sizes["first_difference"])==45,"pairs")
    for k,key in enumerate(("exact","split")):
        raw=text(d/f"matrix-{k}.txt").splitlines()
        for name,table in (("policy",sizes[key]),("suffix",sizes["writer"])):
            fields=[list(map(int,l.split()[1:])) for l in raw if l.startswith(name+" ")]
            need(len(fields)==sum(map(len,table)),name)
            for row in fields:need(table[row[0]][row[1]]==row[-1],"metadata")
    need(len({tuple(map(bool,s)) for s in sizes["writer"]})==10,"minimal memory")
    need(len(sizes["false_positive"])==8 and not sizes["false_negative"],"policy cases")
    print("PASS 4096 admission combinations, 768 timed interventions, 56 controls, 138 six-frame histories")
    print("PASS two invariants, four positive witnesses, five failure controls and 45 state pairs")
    return dict(data=data,table=sizes,cost=record["map"])
def build():
    with tempfile.TemporaryDirectory(prefix="scope-verify-") as td:
        root=Path(td)
        t,d=root/"formal",root/"size"
        for name,out in (("scope_build.py",t),("scope_size.py",d)):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/name,out],cwd=HERE,check=True,timeout=190)
        need(verify(t,d)==verify(),"results differ")
        need(read(t/"record.json")==read(TRIALS/"record.json"),"build drift")
        print("PASS fresh logic, synthesis, traces and solver outcomes")
def page():
    content=text(HERE/"scope.in")
    need(content.count("__SCOPE__")==1,"template")
    return content.replace("__SCOPE__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:build()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("scope_review.py [--all | --write]")
    s=page()
    f=HERE/"Which-No.html"
    if "--write" in sys.argv:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(s)
    need(text(f)==s,"viewer drift")
    print("PASS offline page",len(s.encode()),"bytes")
