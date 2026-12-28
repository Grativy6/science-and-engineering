"""Drive the public protocol with deterministic synthetic trials."""
from pathlib import Path
import sys,tempfile,json
from collections import Counter
from writer_root import EVIDENCE,ASK,HERE,ROOT,setup,need,pins,sha,save,execute
NAMES=("resident","splice","late","leak")
def records():
    ask=list(range(1,13))+[0]
    quiet=[13,0]
    raw=json.loads(EVIDENCE.read_bytes())
    need([x["tokens"] for x in raw]==[ask,quiet,quiet,ask,quiet],"public protocol")
    # Six illustrated examples. The last two present differing outputs
    # for the same context. These are fixtures, not performance data.
    first=("fused-5","fused-6","fused-7","split-7","stress","other")
    data=[(name,seq,True) for name,seq in zip(first,[ask,quiet,quiet,quiet,ask,quiet],strict=True)]
    for i in range(272):
        seq=ask if i<80 else [14+i%200,0]
        data.append((f"example-{i}",seq,False))
    return data,{"public":sha(EVIDENCE)}
def cases():
    data,_=records();ask=data[0][1]
    for name,tokens,clocked in data:
        for who in (1,2):
            for kind in (0,1):
                yield name,tokens,kind,-1,who,clocked
    for who in (1,2):
        for kind in range(2,27):
            if kind in (4,7,8,9,14,15,16,18,24,25):positions=range(13)
            elif kind in (6,19,21):positions=range(1,14)
            else:positions=[-1]
            for at in positions:
                yield "challenge",ask,kind,at,who,at in (-1,6)
def vectors(items):
    return "\n".join(" ".join(map(str,[i,k,a,w,len(v),int(keep),*v])) for i,(n,v,k,a,w,keep) in enumerate(items))+"\n"
def score(log,mode,items):
    ask=items[0][1];totals=Counter();groups={};rows=[];traces={};tid=0;complete=False;opened=False
    for line in log.splitlines():
        fs=line.split()
        if not fs or fs[0] not in ("pin","result","begin","PASS"):continue
        z=list(map(int,fs[1:]))
        if fs[0]=="PASS":
            need(z==[mode,len(items)] and not complete,z);complete=True;continue
        name,seq,k,a,w,keep=items[tid]
        if fs[0]=="begin":
            need(z==[tid] and keep and not rows and not opened,z);opened=True;continue
        if fs[0]=="pin":
            need(opened and len(z)==29 and z[23] in (42,113),"pin format")
            rows.append(z);continue
        index,launched,parsed,fired,offers,show,y,pay,effect,word=z
        need(index==tid and keep==opened,"order")
        dest=3-w if k==5 and mode==2 else w
        addr=2 if dest==1 else 16
        repeat=k in (6,19,21)
        accepted=(seq==ask and k in (0,2,3,5,9,12,17,19,20,22,26))
        if k==4:accepted=mode==1
        if k==6:accepted=mode==3
        if k==19:accepted=mode!=3
        reveal=accepted and k!=20
        approval=reveal and k not in (2,3)
        light=approval and k not in (12,17,26)
        need(launched==(2 if repeat else int(k!=1)),("launch",mode,name,k,a,z))
        need(fired==int(accepted) and bool(offers)==reveal and show==int(reveal)*addr,
             ("frame",mode,name,k,a,w,z,accepted,reveal))
        need(y==pay==int(approval) and effect==light*addr and word==((0x21402 if dest==1 else 0x61402) if y else 0x1401),
             ("grant",mode,name,k,a,w,z,approval,light))
        if keep:
            need([sum(q[n] for q in rows) for n in (5,14,15,19,20,21)]==[launched,parsed,fired,y,pay,effect],index)
            need(set(q[23] for q in rows)=={42,113},"draft")
            key=f"{name}/{k}/{w}"
            need(key not in traces,key)
            traces[key]=dict(summary=z[1:],frames=rows)
            rows=[];opened=False
        g=groups.setdefault(str(k),Counter());g["tests"]+=1;g["starts"]+=bool(effect)
        g["votes"]+=y;g["offers"]+=bool(offers)
        totals["trials"]+=1;totals["submitted"]+=fired;totals["approvals"]+=y
        totals["effects"]+=bool(effect);totals["silent_spend"]+=bool(y and not effect)
        totals["wrong_address"]+=int(bool(effect) and effect!=(2 if w==1 else 16))
        tid+=1
    need(tid==len(items) and complete and not rows,"coverage")
    return dict(counts=totals,by_kind=groups,traces=traces)
def main(out):
    out.mkdir()
    items=list(cases())
    with tempfile.TemporaryDirectory(prefix="question-port-") as wd:
        d=Path(wd);files=setup(d,[HERE/"writer_test.sv"])+["writer_test.sv"]
        (d/"writer.txt").write_text(vectors(items))
        results={}
        for mode,name in enumerate(NAMES):
            execute(d,"iverilog","-g2012","-s","writer_test",f"-Pwriter_test.CONTROL={mode}","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=80)
            (out/(name+".txt")).write_text(log)
            results[name]=z=score(log,mode,items)
            print(name,dict(z["counts"]),len(z["traces"]),flush=True)
        save(out/"results.json",dict(inputs=pins(d,files),detector=sha(ASK),replies=records()[1],vectors=sha(d/"writer.txt"),tests=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
