"""Review the role and temporal integration and rebuild the local viewer."""
from pathlib import Path
import itertools,sys,subprocess as sp,tempfile,json
from echo_build import HERE,SHIFT,need,sha
from role_build import SOURCES,NAMES
from panel_check import analyze
BASE=SHIFT/"cue-01"
TOOLS=HERE.parent/"resident-interlock"/"invoke.py"
def text(p):return p.read_text(encoding="utf8")
def read(p):return json.loads(p.read_bytes())
def verify(t=BASE/"test1",p=BASE/"panel1"):
    m=read(t/"record.json");all_rows=read(t/"frames.json");a=read(p/"results.json")
    need(all(a[k]==v for k,v in analyze(text(p/"test.txt")).items()),"panel")
    for f in SOURCES+[HERE/name for name in ("role_test.sv","role_sequences.svh","role_proof.sv")]:
        need(m["sources"][f.name]==sha(f),f.name)
    for i,name in enumerate(NAMES):
        log=text(t/f"sim-{i}.txt").splitlines()
        data=[list(map(int,l.split()[1:])) for l in log if l.startswith("sample ")]
        summaries=[list(map(int,l.split()[1:])) for l in log if l.startswith("out ")]
        need(len(data)==182 and len(summaries)==26,"samples")
        for j,r in enumerate(all_rows[name]):
            need(summaries[j]==[i,j,r["offer"],r["writes"],r["effect"]],"out")
            for k,row in enumerate(r["frames"]):
                need(data[7*j+k]==[i,j,k]+row,"sample")
                ref=all_rows["exact"][j]["frames"][k]
                need(ref[:9]==row[:9] and ref[15:]==row[15:],"control pins")
    log=text(t/"sim-0.txt")
    for s in ("proposals 2048 positive 6","timed 4608 positive 3072","quotations 72","controls 60"):
        need(s in log,s)
    need(len(m["formal"])==16,"record count")
    for k,v in m["formal"].items():
        result=text(t/(k+".txt"))
        if k in ("monitor","paired"):need("Property proved." in result and "Status = 1" in result,k)
        else:need(f"asserted in frame {v['frame']}" in result and "Status = 0" in result,k)
    table=read(t/"distinguish.json")
    suffix=[list(map(int,l.split()[1:])) for l in log.splitlines() if l.startswith("suffix ")]
    need(len(suffix)==182 and all(table["output"][r][c]==v for r,c,v in suffix),"bounds")
    bits=[[int(bool(v)) for v in row] for row in table["output"]]
    for i,j in itertools.combinations(range(14),2):
        k=table["differences"][f"{i}-{j}"];need(bits[i][k]!=bits[j][k],"nonseparating")
    need([[x["cells"],x["ff"]] for x in m["map"]]==[[397,40],[383,41]],"mapping")
    print("PASS 234 histories, 1638 captured samples, two sampled invariants, six positive witnesses and eight failures")
    print("PASS 196 scored panel trials, 182 state continuations and 91 pairwise separators")
    return dict(panel=a["trials"],rows=all_rows,order=NAMES,cost=m["map"])
def build():
    with tempfile.TemporaryDirectory(prefix="role-replay-") as td:
        d=Path(td);t=d/"soc";p=d/"panel"
        for name,out in (("role_build.py",t),("panel_check.py",p)):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/name,out],cwd=HERE,check=True,timeout=190)
        need(verify()==verify(t,p),"functional drift")
        for f in ("record.json","distinguish.json"):need(read(t/f)==read(BASE/"test1"/f),f)
        need(read(p/"results.json")==read(BASE/"panel1/results.json"),"panel")
        print("PASS fresh build matches all artifacts under review")
def page():
    s=text(HERE/"role.in");need(s.count("__BENCH__")==1,"template")
    style=text(HERE/"scope.in").split("<style>")[1].split("</style>")[0]
    return s.replace("__STYLE__",style).replace("__BENCH__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:build()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("role_review.py [--all | --write]")
    f=HERE/"Who-Acts.html";s=page()
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as g:g.write(s)
    need(text(f)==s,"viewer drift")
    print("PASS",f.name,len(s.encode()),"bytes")
