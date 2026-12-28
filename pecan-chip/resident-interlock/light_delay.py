"""A separate finite timing fixture. Fixed transport delays are in arbitrary simulator slots."""
from light_root import *
from light_run import click_run,route,check,fixture,vectors,MODES
DELAYS=(1,3,5)
def inputs():
    for w in (1,2):
        a,b=route(w),route(3-w)
        for age in range(7):
            # A change in the same coarse slot as the event still has setup
            # in the fixture. There are 'age' complete slots before contact.
            def value(t):return b if 510-age<=t<=510 else a
            normal={t:(edge,r) for t,edge,r in click_run.events(w,a,10,"hold") if t<=500 or t>=520}
            for t in range(501,520):
                sensors=[value(t-lag) for lag in DELAYS]
                d=dict(normal[500][1])
                d.update(reader_step=0,button=int(t>=510),extinguish=63,illuminate=value(t),
                         broken=7,bad_primary=sensors[0],bad_l=sensors[1],bad_r=sensors[2],right_id=5)
                normal[t]=(0,d)
            yield (w,f"delay-{age}"),[(t,*normal[t]) for t in sorted(normal)],1
def parse(s,mode,items):
    # Small independent reader for the delay experiment. Derive each
    # optical input from its own earlier observed physical state.
    result={};trace=[];tag=False
    for line in s.splitlines():
        data=line.split()
        if not data:continue
        if data[0]=="view":
            i,j,*row=map(int,data[1:]);need(j==len(trace) and i==len(result),"row")
            trace.append(row)
        if data[0]=="end":
            from light_run import COLUMNS
            i,*fields=map(int,data[1:]);r=dict(zip(COLUMNS,fields,strict=True))
            (w,key),seq,_=items[i];age=int(key[-1]);a,b=route(w),route(3-w)
            history={x[0]:x for x in trace}
            need(i==len(result) and len(trace)==len(seq),"coverage")
            for t in range(506,520):
                need(history[t][3]==(b if 510-age<=t<=510 else a),"lamp")
                need(history[t][4:7]==[history[t-d][3] for d in DELAYS],"sensor lag")
            need(r["at"]==510 and r["face"]==b and r["request"]==a and r["ready"]==540,"event")
            need([r[k] for k in ("primary","left","right")]==[b if age>=d else a for d in DELAYS],"contact")
            need(r["result"]==(a if age<3 else b) and r["known"] and
                 r["agreed"]==int(age==0 or age>=5),"verdict")
            need(r["lit"]==int(age<(1 if mode=="all" else 3)) and r["writes"]==r["lit"]*4,"release")
            result[str(w)+"/"+key]=dict(r,id=i,rows=trace)
            trace=[]
        if data[0]=="PASS":need(int(data[1])==len(items),"truncated");tag=True
    need(tag and len(result)==len(items)==14,"complete");return result
def main(out):
    out.mkdir();items=list(inputs())
    with tempfile.TemporaryDirectory(prefix="light-delay-") as wd:
        d=Path(wd);fs=assemble(d)+["test.sv"]
        (d/"events.txt").write_text(vectors(items));(d/"test.sv").write_text(fixture())
        stats={}
        for mode in ("all","quorum"):
            kind=MODES.index(mode)
            execute(d,"iverilog","-g2012","-s","light_trial",f"-Plight_trial.KIND={kind}","-o","sim",*fs)
            log=execute(d,"vvp","sim",timeout=40)
            (out/(mode+".txt")).write_text(log)
            rows=parse(log,mode,items)
            stats[mode]=dict(starts=sum(x["lit"] for x in rows.values()),raw=digest(log))
            print(mode,[rows[f"1/delay-{i}"]["lit"] for i in range(7)])
        save(out/"record.json",dict(inputs=pins(d,fs+["events.txt"]),stats=stats,delay=DELAYS))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
