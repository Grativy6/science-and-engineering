"""Validate the clocked private reader, actual retained prefixes and retry behavior."""
from pathlib import Path
from collections import Counter
from ink_root import ROOT,HERE,need,save,execute,pins,assemble,text
from ink_cases import bench,cases,vectors,unpack,order
import sys,tempfile,hashlib
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def score(log,w,fault,items,read_tolerance=0):
    groups={};examples={};done=False;rows=[];i=0
    for line in log.splitlines():
        f=line.split()
        if not f or f[0] not in ("edge","result","PASS"):continue
        if f[0]=="PASS":
            need(f[1:]==[str(w),str(fault),str(len(items))] and i==len(items),"coverage");done=True;continue
        group,name,seq,want,detail=items[i]
        if f[0]=="edge":
            need(detail and int(f[1])==i and len(rows)==int(f[2]),f)
            j=len(rows);q=unpack(f[3],w)
            q.update(bank=int(f[4]),start=int(f[5]))
            k,inputs=seq[j]
            need(q["draft"]==(113 if inputs.get("helper",0) else 42),"draft")
            if j:need(q["raw"]==rows[-1]["bank"],"physical continuity")
            need(q["reading"]==q["raw"]^inputs.get("corrupt",0),"bus")
            if inputs.get("rollback",0):expected=0
            else:
                on=inputs.get("main_ok",1) and inputs.get("present",1)
                fired=inputs.get("settle",1) if on else inputs.get("last_set",0)
                expected=q["raw"]|(q["pending"] if fired and not inputs.get("drop",0) else 0)
            need(expected==q["bank"],"retention")
            if q["durable"] and fault==0:
                goal=order(w,1+q["target_b"])[-1]
                need(q["reading"]==goal and (q["raw"]^goal).bit_count()<=read_tolerance,"early durability")
            rows.append(q);continue
        tid,votes,pulses,commits,bank,starts,mask,first,second,prefix=map(int,f[1:])
        got=bank,starts,mask,prefix
        need(tid==i and want==got,(i,group,name,w,fault,want,got,f))
        if not fault and not name.endswith("/rollback"):
            need(starts<=commits<=votes and starts<=1,"one-use")
        if detail:
            need(len(rows)==len(seq) and rows[-1]["bank"]==bank,(group,name,"frames"))
            need(sum(int(bool(x['start'])) for x in rows)==starts and sum(bool(x['program_bit']) for x in rows)==pulses,"totals")
            examples[group+"/"+name]=dict(stats=list(map(int,f[2:])),rows=rows)
        c=groups.setdefault(group,Counter());c["cases"]+=1;c["starts"]+=starts;c["voted"]+=votes
        c["physical_sets"]+=pulses;c["closed"]+=commits;c["duplicates"]+=int(starts>1)
        c["prefix_on_cut"]+=int(prefix>0 and prefix not in (order(w,1)[-1],order(w,2)[-1]))
        i+=1;rows=[]
    need(done and not rows,"coverage")
    return {k:dict(v) for k,v in groups.items()},examples
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="three-strokes-") as wd:
        d=Path(wd);files=assemble(d)+["bench.sv"];(d/"bench.sv").write_text(bench())
        output={}
        for w in (2,3,5):
            for f in range(4):
                items=list(cases(w,f));k=f"w{w}f{f}";data=vectors(items)
                (d/"commands.txt").write_text(data)
                execute(d,"iverilog","-g2012","-Wall","-s","ink_trial",f"-Pink_trial.W={w}",f"-Pink_trial.FAULT={f}","-o","sim",*files)
                p=execute(d,"vvp","sim",timeout=95)
                (out/(k+".txt")).write_text(p)
                counts,stories=score(p,w,f,items)
                print(k,len(items),"edges",sum(len(x[2]) for x in items),"cuts",counts.get("cut",{}),flush=True)
                output[k]=dict(inputs=digest(data),counts=counts,examples=len(stories))
        save(out/"runs.json",dict(files=pins(d,files),results=output))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
