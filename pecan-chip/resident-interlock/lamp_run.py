"""Clock the full system with actual independent reference and reader events."""
from lamp_events import *
from post_run import digest
from collections import Counter
def parse(log,params,items):
    i=0;records=[];rows=[];done=False
    for line in log.splitlines():
        s=line.split()
        if not s:continue
        if s[0]=="PASS":need(list(map(int,s[1:]))==[*params,len(items)],"coverage");done=True
        if s[0]=="obs":
            n,j,*fields=map(int,s[1:])
            need(i==n and len(rows)==j and len(fields)==14,"frame")
            rows.append(fields)
        if s[0]!="end":continue
        n,size,vote,refs,bank,internal,starts,high,first,trip,rises,falls=map(int,s[1:])
        group,meta,stim,kept=items[i]
        w=meta[0]
        need(i==n and size==len(stim) and len(rows)==(size if kept else 0),"length")
        need((vote>=0 or (starts==0 and not internal)) and refs==sum(bool(r["edges"]&2) for r in stim),(meta,vote))
        if kept:
            prev=0;rises_at=[];expected=0;times=0
            for j,(x,data) in enumerate(zip(rows,stim,strict=True)):
                edge,reader,age,seen_vote,raw,before,lamp,prior,armed,capture,trip_signal,who,phase,events=x
                times+=int(vote>=0 and j>vote and edge&2!=0)
                need(edge==data["edges"] and age==times and (lamp & ~before)==0 and
                     (not lamp or lamp==(1 if w==1 else 8)),(n,j))
                if lamp and not prev:rises_at.append(j)
                expected+=int(bool(lamp));prev=lamp
            need(high==expected and len(rises_at)==starts and first==(rises_at or [-1])[0],"edges")
        records.append(dict(start=starts,on=high,raw_on=internal,first=first,trip=trip,bank=bank,
            transitions=rises,falls=falls,press=vote,pins=rows))
        i+=1;rows=[]
    need(done and i==len(items),"incomplete")
    return records
def summarize(records,items):
    c=Counter()
    for i,z in enumerate(records):
        group,meta,stim,_=items[i];c["trials"]+=1
        c["start"]+=z["start"];c["multiple"]+=int(z["start"]>1)
        c["delta"]+=int(z["transitions"]!=z["start"])
        c["raw_suppressed"]+=int(z["raw_on"] and not z["start"])
    return dict(c)
def main(out):
    out.mkdir();items=inputs()
    with tempfile.TemporaryDirectory(prefix="second-clock-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"commands.txt").write_text(vectors(items))
        totals={}
        for name,(mode,early) in MODES.items():
            execute(d,"iverilog","-g2012","-s","lamp_trial",f"-Plamp_trial.MODE={mode}",f"-Plamp_trial.EXTRA={early}","-o","sim",*files)
            result=execute(d,"vvp","sim",timeout=70)
            (out/(name+".txt")).write_text(result)
            r=parse(result,(mode,early),items);totals[name]=summarize(r,items)
            print(name,totals[name],flush=True)
        save(out/"record.json",dict(files=pins(d,files+["commands.txt"]),totals=totals))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
