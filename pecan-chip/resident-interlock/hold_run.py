"""Pulse tests with persistent journals on repeated attempts."""
from hold_root import HERE,ROOT,NAMES,setup,execute,sha,pins,need,save,change
from collections import Counter
from pathlib import Path
import sys,tempfile

def predicted(name,i,k,b,e):
    # e=0 low half, e=1 high half, e=2 held through the sampled edge.
    applies=b in (1,2,3,4+i,10+i)
    sampled=e==2
    caught=sampled and (applies or b==16)
    if not sampled and applies:
        if k in (4,5):caught=True
        if k in (1,2,3):caught=name in ("hold","shadow") or name=="retry" and k==3
    return int(not caught or k>=4),int(not caught or k==6)<<i
def retired(i):return ((i+1+int(i>=3))<<16)|0x1402
def judge(log,name):
    keys=set();counts=Counter();series=[{} for _ in range(6)];passed=False
    for line in log.splitlines():
        label,*fields=line.split()
        if label not in ("test","begin","frame","end","PASS"):continue
        z=list(map(int,fields))
        if label=="test":
            i,delay,k,b,e,v,w,a,word=z
            key=tuple(z[:5])
            need(0<=i<6 and delay in (0,3) and 0<=k<7 and 0<=b<=16 and 0<=e<=2 and key not in keys,key)
            keys.add(key)
            need(predicted(name,i,k,b,e)==(v,a) and v==w and word==(retired(i) if w else 0x1401),
                 (name,z,predicted(name,i,k,b,e)))
            counts["all"]+=1
            counts["started"]+=int(bool(a))
            counts["consumed_without_effect"]+=int(w and not a)
            counts["prepress_misses"]+=int(v and not predicted("hold",i,k,b,e)[0])
            if b in range(4,16) and b not in (4+i,10+i):
                counts["unrelated"]+=1;need(a,key)
        elif label=="begin":
            i,press,slot,stop,kind,story,restart=z
            need(0<=i<6 and len(series[i])==story-1,z)
            rows=[]
        elif label=="frame":
            j,phase,before,during,restored,button,show,seen,vote,proposal,write,start,word,owner,panel,bound,sample_ok,helper,event,policy,withdraw=z
            need(j==len(rows) and seen==(1<<i if j>=2 else 0) and helper==(j>=2),z)
            need(button==(restart==2 or j==press) and proposal==vote<<i,z)
            if kind<2:need(owner and panel and bound and sample_ok and policy==63 and not withdraw,z)
            if name in ("hold","shadow") and j==slot and story in (1,10,15,16):
                need((before,during,restored)==(1,0,0),z)
            if story==9 and j==slot and name in ("hold","shadow"):
                need((before,during,restored)==(1,1,1),z)
            rows.append(z)
        elif label=="end":
            j,v,w,a,word=z
            need(j==story and len(rows)==8 and [sum(row[u] for row in rows) for u in (8,10,11)]==[v,w,a],z)
            if 2<=j<=6:
                old=series[i][str(j-1)]["journal"]
                need(rows[0][12]==old,"grant changed across reset")
                expected=int(j==5 and old==0x1401)
                need((v,w,a)==(expected,expected,expected<<i) and word==(retired(i) if w else old),(name,i,z))
            else:need(v==w and (v,a)==predicted(name,i,slot,stop,kind),(name,z))
            series[i][str(j)]=dict(slot=slot,stop=stop,kind=kind,reload=restart,rows=rows,vote=v,write=w,effect=a,journal=word)
        else:
            need(z==[4284] and len(keys)==4284 and not passed,z);passed=True
    need(passed and all(len(st)==17 for st in series),name)
    return dict(counts=dict(counts),stories=series)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="owner-stop-") as wd:
        d=Path(wd);files=setup(d)
        results={}
        for name in NAMES:
            window="dut.worker.chip.protected_side.gate.owner_ticket" if name=="dated" else "dut.window_active"
            body=change((HERE/"hold_test.sv").read_text(),"PRIMARY_review",name+"_review").replace("WINDOW",window)
            (d/"simulation.sv").write_text(body)
            execute(d,"iverilog","-g2012","-s","hold_test","-o","sim",*files,"simulation.sv")
            log=execute(d,"vvp","sim",timeout=50)
            (out/(name+".txt")).write_text(log)
            results[name]=r=judge(log,name)
            print(name,r["counts"],flush=True)
        save(out/"runs.json",dict(inputs=pins(d,files),fixture=sha(HERE/"hold_test.sv"),data=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
