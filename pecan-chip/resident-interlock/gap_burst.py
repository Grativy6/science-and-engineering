"""Duty-cycle the extra data wire before its modeled inertial delay.
The clocks and ordinary display paths remain present.
"""
from gap_root import *
import gap_run as sim
from collections import Counter
WIDTHS=(2,3,4,6,20)
def fixture():
    s=sim.fixture()
    s=change(s,"W=7,KIND=0,STAGES=2","W=7,KIND=0,STAGES=2,WIDTH=4")
    s=change(s,"    assign #40 slow=send;","""    reg poll_window;
    wire transmit=send && poll_window;
    assign #40 slow=transmit;""")
    s=change(s,"                    if(idx==0)drove_at=$time;","""                    poll_window=(instant%20==0 || instant%20>=21-WIDTH);
                    if(idx==0)drove_at=$time;""")
    return s
def cases():
    for w in (1,2):
        for mode in ("clean","light","electrical","blind_optics","hidden","owner","swap","held","stuck","writing","cut","tap","clock_gap"):
            a,seq,keep=sim.drive(w,mode,keep=True)
            assert not a["fast"]
            # Every data change is retained. Add explicit window boundaries
            # even when all the other signal values are stable.
            table={t:(edge,q) for t,edge,q in seq}
            d={}
            for t in range(max(table)+1):
                if t in table:
                    edge,d=table[t]
                elif t%20 in (1,15,17,18,19):
                    table[t]=(0,{**d,"reader_step":0})
            yield a,[(t,*table[t]) for t in sorted(table)],keep
def read(s,width,mode,items):
    result={};rows={};complete=False
    for l in s.splitlines():
        f=l.split()
        if not f:continue
        if f[0]=="view":
            i,j,*q=map(int,f[1:])
            need(j==len(rows.get(i,[])),"view")
            rows.setdefault(i,[]).append(q)
        if f[0]=="end":
            i,*a=map(int,f[1:]);info,seq,_=items[i]
            z=dict(zip(sim.COLUMNS,a,strict=True))
            k=sim.key(info);event=info["name"];r=rows[i]
            need(len(r)==len(seq) and all(q[0]==v[0] for q,v in zip(r,seq)),k)
            if event=="clean":
                before={q[0]:q for q in r}
                need(before[520][12]==int(width>=4),(width,k,before[520]))
                if width==4:
                    need(before[530][12]==0 and before[540][12]==1,"intermittent return")
            if event in ("clean","swap","hidden","clock_gap"):
                need(z["lit"]==(width>=4),(width,k,mode,z["lit"]))
            if event in ("light","electrical","blind_optics"):
                need(z["lit"]==(width>=4 and mode=="poll"),(width,k,mode,z["lit"]))
            if event in ("held","tap","owner","cut"):need(not z["lit"],k)
            result[k]=dict(vote=z["vote"],bank=z["bank"],lit=z["lit"],start=z["start"],
                edges=[[q[0],q[11],q[12]] for q in r if 501<=q[0]<=560])
        if f[0]=="PASS":need(int(f[1])==len(items),"count");complete=True
    need(complete and len(result)==len(items),"cases")
    return result
def main(out):
    out.mkdir();items=list(cases());v=sim.vectors(items);stats={}
    with tempfile.TemporaryDirectory(prefix="burst-") as wd:
        d=Path(wd);fs=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(v)
        for width in WIDTHS:
            for mode in ("panel","poll"):
                k=MODES.index(mode)
                execute(d,"iverilog","-g2012","-s","gap_trial",f"-Pgap_trial.KIND={k}",f"-Pgap_trial.WIDTH={width}","-o","sim",*fs)
                log=execute(d,"vvp","sim",timeout=55);key=f"{mode}-{width}"
                (out/(key+".txt")).write_text(log)
                data=read(log,width,mode,items)
                stats[key]=digest(log)
                print(key,"clean",data["1/clean"]["lit"],"flash",data["1/light"]["lit"],flush=True)
        save(out/"summary.json",dict(inputs=pins(d,fs+["events.txt"]),hashes=stats))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
