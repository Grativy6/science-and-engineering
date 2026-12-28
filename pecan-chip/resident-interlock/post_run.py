"""Audit compiled traces against independent timing and scope predictions."""
from pathlib import Path
from collections import Counter
import sys,tempfile,json,hashlib
from post_root import assemble,CONFIG,HERE,need,execute,save,sha,pins
from post_cases import experiments,bench,decode,vectors
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def parse(log,variant,items):
    cases={};stats=Counter();groups={};rows=[];done=False;idx=0
    for line in log.splitlines():
        tok=line.split()
        if not tok or tok[0] not in ("end","pin","PASS"):continue
        if tok[0]=="PASS":
            need(list(map(int,tok[1:]))==[*CONFIG[variant],len(items)] and idx==len(items),variant)
            done=True;continue
        name,w,seq,want,keep=items[idx]
        if tok[0]=="pin":
            need(keep and int(tok[1])==idx and int(tok[2])==len(rows)+1,"clock")
            q=decode(tok[3]);lab,driver=seq[len(rows)+1]
            need(q["draft"]==(113 if driver["helper"] else 42),(name,w,lab))
            if q["confirm"]:need(driver.get("button")==1 and q["show"] in (2,16),"owner")
            rows.append(q);continue
        item=list(map(int,tok[1:]));tid,n,launch,match,cue,shown,y,wr,start,word=item
        route=2 if w==1 else 16
        need(tid==idx and n==len(seq) and word==((0x21402 if w==1 else 0x61402) if wr else 0x1401),(idx,name,item))
        need(start in (0,route) and shown in (0,route) and int(bool(start))<=wr<=y<=cue<=match<=launch,item)
        correct=(start==(route if want=="yes" else 0) and wr==(want!="no"))
        if variant in ("shared","reference"):need(correct,(variant,idx,name,w,want,item))
        if keep:
            need(len(rows)==n-1,"frames")
            for j,k in enumerate(("launch","match_card","submit_cue","confirm","wr","effects")):
                need(sum(r[k] for r in rows)==[launch,match,cue,y,wr,start][j],(name,w,k))
            key=f"{name}/{w}";need(key not in cases,key)
            cases[key]=dict(result=item[2:],pins=rows)
        group=name if name in ("edge","replay","grid") else "selected"
        count=groups.setdefault(group,Counter())
        for c in (stats,count):
            c["trials"]+=1;c["matches"]+=match;c["admitted"]+=cue;c["writes"]+=wr
            c["effects"]+=int(bool(start));c["extra"]+=int(bool(start) and want!="yes")
            c["lost"]+=int(bool(not start) and want=="yes");c["unwanted_spend"]+=int(wr and want=="no")
        rows=[];idx+=1
    need(done and not rows and len(cases)==sum(x[-1] for x in items),"coverage")
    return dict(counts=dict(stats),groups={k:dict(c) for k,c in groups.items()},cases=cases)
def controls(d):
    witnesses={"event":"never","borrow":"helper","scope":"combined","held":"stuck",
        "catchup":"during","actor":"other","key":"held_reboot","reported":"helper_post","sampled":"pulse"}
    need(d["shared"]==d["reference"],"independent storage")
    for w in (1,2):
        for mode,story in witnesses.items():
            right=d["shared"]["cases"][f"{story}/{w}"]["result"]
            broken=d[mode]["cases"][f"{story}/{w}"]["result"]
            need(not right[6] and broken[6]==(2 if w==1 else 16),(mode,story,right,broken))
        one=d["shared"]["cases"][f"yes/{w}"];two=d["shared"]["cases"][f"never/{w}"]
        need(one["result"][:2]==two["result"][:2]==[1,1] and one["result"][2]==1 and two["result"][2]==0,"paired")
        for a,b in zip(one["pins"],two["pins"],strict=True):
            for k in ("launch","match_card","writer_reset_n","draft"):
                need(a[k]==b[k],("identical private frame",w,k))
    return witnesses
def main(out):
    out.mkdir()
    items=experiments()
    with tempfile.TemporaryDirectory(prefix="two-turns-") as wd:
        d=Path(wd);files=assemble(d)+["bench.sv"]
        (d/"bench.sv").write_text(bench())
        (d/"drive.txt").write_text(vectors(items))
        print("trials",len(items),"edges",sum(len(z[2]) for z in items),flush=True)
        tests={}
        for variant,(style,mode) in CONFIG.items():
            execute(d,"iverilog","-g2012","-s","post_test",f"-Ppost_test.STYLE={style}",f"-Ppost_test.MODE={mode}","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=70)
            (out/(variant+".txt")).write_text(log)
            tests[variant]=result=parse(log,variant,items)
            print(variant,result["counts"],flush=True)
        w=controls(tests)
        save(out/"trials.json",dict(inputs=pins(d,files+["drive.txt"]),cases=len(items),witnesses=w,
            totals={k:dict(counts=z["counts"],groups=z["groups"]) for k,z in tests.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
