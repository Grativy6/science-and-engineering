"""Did the person press on the right card? Replay the original enabled reader."""
from edge_root import *
from edge_run import fixture,stream,waits,vectors,parse
from ink_cases import route,DEFAULT
from copy import deepcopy
ROOT=SHIFT/"press-01"
def commands(w,at=26,length=1,condition="late",pos=0,extra=0,late=False):
    seq=stream(w,waits((extra,0,0,0),0));out=[]
    for i,(name,row) in enumerate(seq):
        if i==at:
            for j in range(length):
                d={**row,"edges":2,"ref_ok":1,"button":0}
                if j>=pos and condition in ("held","wrong_held","invalid_held","dark_held","early"):
                    d["button"]=1
                if j==pos:
                    if condition in ("wrong_held","wrong","sub_wrong"):d["wrong"]=1
                    if condition in ("invalid_held","sample"):d["sample_ok"]=0
                    if condition in ("dark_held","panel"):d["panel_ok"]=0
                    if condition=="key":d["button"]=1
                    if condition=="other":d["deny"]=3-w
                    if condition=="selected":d["deny"]=w
                    if condition=="observer":d["ref_ok"]=0
                    if condition=="replace":d["replace"]=1
                    if condition=="work":d["cancel_name"]=1
                    if condition=="draft":d["helper"]=1-row.get("helper",0)
                    if condition=="owner":d["owner_live"]=0
                    if condition=="reset":d["main_ok"]=0
                out.append(d)
        d={**row,"edges":3,"ref_ok":1}
        if name=="decision" and late:d["owner_live"]=0
        out.append(d)
    return out
def items():
    for w in (1,2):
        for at,length,mode in ((26,0,"late"),(26,1,"late"),(26,1,"held"),(26,1,"wrong_held"),
          (26,1,"invalid_held"),(26,1,"dark_held"),(26,6,"late"),(26,96,"late"),(26,1,"observer"),
          (26,1,"selected"),(26,1,"other"),(27,1,"sample"),(44,1,"wrong"),(44,1,"observer")):
            yield ("old",(w,at,length,mode),commands(w,at,length,mode),1)
def bench():
    s=fixture()
    return change(s,"                    if(vote)begin","""                    if(trace)$display("panel %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        t,i,phase,show,seen,button,sample_ok,ref_ok,reader_step,vote,credit,draft);
                    if(vote)begin""")
def observe(log):
    cases=list(items())
    r=parse(log,(0,0),cases);report=[]
    for i,(_,m,s,_) in enumerate(cases):
        w,at,n,name=m
        q=r[i]
        pins=[list(map(int,l.split()[3:])) for l in log.splitlines() if l.startswith(f"panel {i} ")]
        need(len(pins)==len(s),"monitor")
        if name=="wrong_held":
            prior,hold,release=pins[25:28]
            need(prior[1]==prior[2]==route(w) and not prior[3] and hold[2]==route(3-w) and hold[3] and not hold[6]
             and release[1]==release[2]==route(w) and release[3] and release[6],"pair")
            valid=report[-2]
            need(valid["name"]=="late" and valid["length"]==1,"control")
            need([row for row in pins if row[6]]==[row for row in valid["panel"] if row[6]],"observed by reader")
        report.append(dict(who=w,where=at,length=n,name=name,press=q["press"],starts=q["transitions"],bank=q["bank"],panel=pins))
    return report
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="press-observer-") as wd:
        d=Path(wd);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(bench());(d/"commands.txt").write_text(vectors(list(items())))
        execute(d,"iverilog","-g2012","-s","edge_trial","-o","sim",*files)
        log=execute(d,"vvp","sim");(out/"old.txt").write_text(log)
        rows=observe(log)
        for r in rows[:14]:print(r["where"],r["length"],r["name"],r["press"],r["starts"],r["bank"])
        save(out/"old.json",dict(inputs=pins(d,files+["commands.txt"]),records=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
