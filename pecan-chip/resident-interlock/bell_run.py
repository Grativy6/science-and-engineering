"""Offline scoring of actual signals, with a cold restart per input history."""
from bell_root import *
import sys
from bell_cases import bench,programs,vectors,unpack,NORMAL
from collections import Counter
def score(log,name,items):
    counts=Counter();cases={};rows=[];i=0;done=False
    for line in log.splitlines():
        r=line.split()
        if not r or r[0] not in ("pin","end","PASS"):continue
        if r[0]=="PASS":
            need(r[1:]==[str(NAMES.index(name)),str(len(items))] and i==len(items),name)
            done=True;continue
        key,w,plan,paid,yes,keep=items[i]
        if r[0]=="pin":
            need(keep and int(r[1])==i and len(rows)+1==int(r[2]),r)
            q=unpack(r[3]);label,info=plan[len(rows)+1]
            need(q["draft"]==(113 if info["helper"] else 42),r)
            if q["launch"] and name not in ("helper","tie"):
                need(q["resident"]==228 and q["wants"]==(info["u"]>2*info["v"]+1),"local score")
            rows.append(q);continue
        idx,launched,wants,cue,card,vote,spent,act,word=map(int,r[1:])
        addr=1 if w==1 else 8
        need(idx==i and act in (0,addr) and card in (0,addr) and
             int(bool(act))<=spent<=vote<=cue<=wants<=launched and word==((0x11402 if w==1 else 0x51402) if spent else 0x1401),r)
        if name in ("high","valid"):
            need(spent==paid and act==yes*addr,(i,name,key,w,paid,yes,r))
        counts["tests"]+=1;counts["starts"]+=int(bool(act));counts["retired"]+=spent
        counts["extra"]+=int(bool(act) and not yes);counts["lost"]+=int(yes and not act)
        if not keep:
            counts["matrix"]+=1;counts["matrix_starts"]+=int(bool(act))
        else:
            for k,value in (("launch",launched),("wants",wants),("send_cue",cue),("confirm",vote),("wr",spent),("effects",act)):
                need(sum(q[k] for q in rows)==value,(k,r))
            cases[f"{key}/{w}"]=dict(summary=list(map(int,r[2:])),pins=rows)
        rows=[];i+=1
    need(done and not rows,"coverage")
    return dict(counts=dict(counts),stories=cases)
def verify(results):
    need(results["high"]==results["valid"],"reference")
    for name,key in (("zero","held"),("relay","relay"),("stale","stale"),("helper","helper"),("tie","tie")):
        for w in (1,2):
            trial=f"{key}/{w}"
            a=results["high"]["stories"][trial]["summary"];b=results[name]["stories"][trial]["summary"]
            need(not a[6] and b[6],(name,key,a,b))
def main(out,short):
    out.mkdir()
    small=list(programs(False));large=list(programs(True)) if not short else small
    with tempfile.TemporaryDirectory(prefix="bell-in-") as temp:
        d=Path(temp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(bench())
        (d/"large.dat").write_text(vectors(large));(d/"small.dat").write_text(vectors(small))
        collected={}
        for index,name in enumerate(NAMES):
            broad=name in ("high","valid","zero")
            items=large if broad else small
            (d/"drive.txt").write_bytes((d/("large.dat" if broad else "small.dat")).read_bytes())
            execute(d,"iverilog","-g2012","-s","bell_test",f"-Pbell_test.MODE={index}","-o","sim",*files)
            s=execute(d,"vvp","sim",timeout=90)
            (out/(name+".txt")).write_text(s)
            collected[name]=q=score(s,name,items)
            print(name,q["counts"],flush=True)
        verify(collected)
        save(out/"runs.json",dict(inputs=pins(d,files+["large.dat","small.dat"]),counts={k:v["counts"] for k,v in collected.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),"--short" in sys.argv)
