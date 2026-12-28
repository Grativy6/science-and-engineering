"""Actual controller sweeps, independently scored settled return words, and transition controls."""
from wire_check import HERE,WIDTH,LABEL,need,setup,save,execute,sha
from pathlib import Path
from collections import Counter
import sys,tempfile,json,itertools
def wire(kind,value,request):
    label={0:0,1:1,2:2,4:3,8:5,16:6,32:7}.get(value,4)
    return [value,label,0 if not value else 3 if value==request else 1,
            label|(8 if label.bit_count()%2==0 else 0),
            1 if not value else 2 if value==request else 4][kind]
def receive(kind,packet,request):
    if kind in (1,3):
        if kind==3 and packet.bit_count()%2!=1:return 63,0
        return [0,1,2,4,63,8,16,32][packet%8],1
    if kind==2:return (0 if packet==0 else request if packet==3 and request else 63),1
    if kind==4:
        if packet==1:return 0,1
        if packet==2 and request:return request,1
        return 63,int(packet==4)
    return packet,1

def verify(log,mode,out=None):
    width=WIDTH[mode]
    count=Counter();stages=[Counter() for _ in range(7)]
    traces={};samples=[];rows=set();summary=None
    for line in log.splitlines():
        if line.startswith("run "):
            i,k,v,f,src,dst,valid,ref,observed,y,w,r,y2,r2=map(int,line.split()[1:])
            key=(i,k,v,f)
            need(0<=i<6 and 0<=k<7 and 0<=v<64 and f in [0]+[1<<j for j in range(width)] and key not in rows,key)
            rows.add(key)
            need(src==wire(mode,v,ref) and dst==src^f and (observed,valid)==receive(mode,dst,ref),("link",key))
            need(ref==(1<<i if 2<=k<=5 else 0),("display",key))
            truth=k in (0,6) or (v==0 if k==1 else v==ref)
            passes=k==6 or valid and (k==0 or (observed==0 if k==1 else observed==ref))
            need(y2==int(truth or k>3) and r2==int(truth)<<i,("reference",key))
            need(y==w==int(passes or k>3) and r==int(passes)<<i,("gate",key,y,w,r,passes))
            if f:
                for stats in (count,stages[k]):
                    stats["faults"]+=1
                    stats["extra_effects"]+=int(bool(r and not r2))
                    stats["extra_approvals"]+=int(bool(y and not y2))
                    stats["withheld"]+=int(bool(r2 and not r))
                    stats["retired_quiet"]+=int(bool(w and not r))
                    stats["detected"]+=int(not valid)
                    stats["wrong_single_card"]+=int(bool(r and not r2 and v.bit_count()==1 and v!=r))
            else:
                count["nominal"]+=1;need((r,y)==(r2,y2),"clean")
        elif line.startswith("row "):
            m,slot,n,*pins=map(int,line.split()[1:])
            need(m==mode and n==len(samples) and len(pins)==16,"row")
            samples.append(pins)
        elif line.startswith("end "):
            m,k,v,f,replay,y,w,r,y2,r2=map(int,line.split()[1:])
            need(m==mode and len(samples)==8 and sum(s[9] for s in samples)==y and sum(s[10] for s in samples)==w and
                 sum(s[11] for s in samples)==r and sum(s[12] for s in samples)==y2 and sum(s[14] for s in samples)==r2,"trace")
            stem=f"{k}/{v}/{f}/{replay}";need(stem not in traces,stem)
            traces[stem]=dict(rows=samples,confirm=y,write=w,effect=r,clean_vote=y2,clean_effect=r2)
            samples=[]
        elif line.startswith("summary "):summary=list(map(int,line.split()[1:]))
    need(len(rows)==2688*(1+width) and len(traces)==21*(1+width)+1+int(mode>=3),"coverage")
    need(summary==[mode,count["nominal"],count["faults"],count["extra_effects"],count["withheld"],
                   count["extra_approvals"],count["retired_quiet"],stages[1]["extra_approvals"]],"summary")
    if mode>=3:
        need(count["detected"]==count["faults"] and not count["extra_effects"] and not count["extra_approvals"],mode)
        need(traces[f"3/4/{10 if mode==3 else 6}/0"]["effect"]==1,"two-bit witness")
    else:need(count["extra_effects"] and count["extra_approvals"],mode)
    need(traces["3/4/0/1"]["effect"]==1 and not traces["3/4/0/1"]["clean_effect"],"delay")
    return dict(counts=count,stages=stages,traces=traces)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="one-line-") as wd:
        d=Path(wd);files=setup(d,[HERE/"wire_sweep.sv"])
        meta={}
        for m,name in enumerate(LABEL):
            cmd=["iverilog","-g2012","-s","wire_sweep",f"-Pwire_sweep.KIND={m}"]
            execute(d,*cmd,"-o","sim",*files,"wire_sweep.sv")
            log=execute(d,"vvp","sim",timeout=75)
            (out/(name+".txt")).write_text(log)
            result=verify(log,m)
            print(name,dict(result["counts"]),flush=True)
            if m:
                execute(d,*cmd,"-Pwire_sweep.DIRECT=1","-o","sim",*files,"wire_sweep.sv")
                raw=execute(d,"vvp","sim")
                (out/(name+"-transient.txt")).write_text(raw)
                result["raw_end"]=next(list(map(int,l.split()[1:])) for l in raw.splitlines() if l.startswith('end '))
                need("transient " in raw and result["raw_end"][-5:]==[1,1,0,0,0],name)
            meta[name]=result
        save(out/"results.json",dict(inputs={f:sha(d/f) for f in files+['wire_sweep.sv']},cases=meta))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
