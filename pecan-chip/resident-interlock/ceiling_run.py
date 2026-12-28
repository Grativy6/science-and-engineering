"""Measure the edge budget on the actual seven-cell writer."""
from ceiling_root import *
from ink_cases import hold,lead,bench,unpack
from seven_run import vectors,normal,digest
from itertools import product
from copy import deepcopy
from collections import Counter
def fixture():
    s=normal(bench())
    s=change(s,"module ink_trial #(parameter integer W=5,FAULT=0);",
        "module ink_trial #(parameter integer W=7,FAULT=0,STYLE=0);\n    integer limit_edge,last_vote;\n    wire expiry;wire [1:0] cost;wire [2:0] credit;")
    s=change(s,"ink_top #(.W(W),.FAULT(FAULT))","timed_ink #(.STYLE(STYLE))")
    s=change(s,"granted=0;programs=0;","granted=0;programs=0;limit_edge=-1;last_vote=-1;")
    s=change(s,"granted=granted+1;","granted=granted+1;last_vote=i;")
    s=change(s,"observation={phase,","""if(expiry)begin
                        if(limit_edge>=0 || durable || |program_bit)$fatal(1,"expiry");
                        limit_edge=i;
                    end
                    observation={expiry,credit,cost,phase,""")
    s=change(s,"if(|effects)begin","""if(|effects)begin
                        if(STYLE<2 && (last_vote<0 || i-last_vote<18 || i-last_vote>25 || limit_edge>=last_vote))
                            $fatal(1,"clock bound");""")
    s=change(s,'$display("result %0d', '$display("age %0d %0d %0d",t,last_vote,limit_edge);\n                $display("result %0d')
    return s
def waits(counts,kind):
    rows=[("reserve",{})]
    for number,n in enumerate(counts):
        where=(number+1)%3 if kind=="rotate" else kind
        rows+=[("no capacity",dict(cmd_ready=0)) for _ in range(n if where==0 else 0)]
        rows.append(("program",{}))
        rows+=[("waiting",dict(settle=0)) for _ in range(n if where==1 else 0)]
        rows.append(("ack",{}))
        rows+=[("no sample",dict(readable=0)) for _ in range(n if where==2 else 0)]
        rows.append(("read 1",{}))
        if kind=="retry":
            for _ in range(n):
                rows+=[("read lost",dict(readable=0)),("read 1",{})]
        rows.append(("read 2",{}))
    return rows+[("decision",{}),("tail",{}),("end",{})]
def stream(person,rows,pause=0):
    start=lead(person)
    return start[:-1]+hold(person,[("owner wait",{}) for _ in range(pause)])+start[-1:]+hold(person,rows)
def cases():
    for who in (1,2):
        for kind in ("rotate",0):
            for a,b,c,d in product(range(9),repeat=4):
                total=a+b+c+d
                if total>8:continue
                rows=waits((a,b,c,d),kind)
                key=f"{who}/{kind}/{a}{b}{c}{d}"
                yield "allocation",key,stream(who,rows),total,False
        for pos in range(4):
            for n in range(6):
                loads=[n if k==pos else 0 for k in range(4)]
                rows=waits(loads,"retry")
                yield "reads",f"{who}/{pos}/{n}",stream(who,rows),2*n,False
        for n in range(7):
            rows=waits([1,2,3,1],"rotate")
            yield "owner",f"{who}/{n}",stream(who,rows,n),7,False
        for key in ("plain","limit","over","retry","renew","hung","stops","fixture","last","earliest","pending_cut","reset","twice","early_loss","recovered","late_cut","clock","wrong","ack_repeat"):
            rows=waits([1,2,3,1],"rotate");extra=7
            if key=="plain":rows=waits([0]*4,0);extra=0
            if key=="earliest":rows=waits([7,0,0,0],0)
            if key=="over":rows=waits([1,2,3,2],"rotate");extra=8
            if key=="retry":rows=waits([1]*4,"retry");extra=8
            if key=="renew":rows=waits([4]*4,0);extra=16
            if key=="hung":rows=waits([48,0,0,0],1);extra=48
            if key=="ack_repeat":rows[6:6]=[("stale ack",dict(phantom=1)) for _ in range(13)];extra=20
            if key=="clock":rows=waits([1,0,0,0],0);extra=1
            if key=="stops":rows[4][1]["pulse"]=who
            if key=="fixture":rows[6][1]["pulse"]=3-who
            if key=="last":rows[-3][1]["pulse"]=who
            if key=="wrong":rows[2][1]["wrong"]=1
            s=stream(who,rows)
            if key in ("pending_cut","reset","twice","early_loss","recovered","late_cut"):
                other=3-who;second=stream(other,waits([0]*4,0))
                if key in ("pending_cut","reset"):
                    completed=next(t for t,(label,_) in enumerate(s) if label=="ack")
                    s=s[:completed+int(key=="reset")]+second
                if key=="twice":s=s+second
                if key=="early_loss":s=stream(who,waits([12,0,0,0],0))+second
                if key=="recovered":s=stream(who,waits([0,12,0,0],1))+second
                if key=="late_cut":s=s[:-3]+second
            yield "story",f"{who}/{key}",s,extra,True
        for j in range(1,26):
            for kind,mask in enumerate((who,3-who,0)):
                rows=waits([1,2,3,1],"rotate")
                if mask:rows[j-1][1]["pulse"]=mask
                else:rows[j-1][1]["sample_ok"]=0
                yield "veto",f"{who}/{j}/{kind}",stream(who,rows),7,False
def judge(log,style,items):
    rows=[];grouped={};stories={};edges=[];n=0;done=False
    for line in log.splitlines():
        f=line.split()
        if not f or f[0] not in ("edge","result","age","PASS"):continue
        if f[0]=="PASS":
            need(f[1:]==["7","0",str(len(items))] and n==len(items),"complete");done=True;continue
        group,key,seq,extra,keep=items[n]
        who=int(key.split("/")[0]);target=1 if who==1 else 8
        if f[0]=="edge":
            need(keep and int(f[1])==n and int(f[2])==len(rows),line)
            x=int(f[3],16);v=unpack(format(x & ((1<<108)-1),"x"),7)
            v.update(expiry=(x>>113)&1,credit=(x>>110)&7,cost=(x>>108)&3,bank=int(f[4]),start=int(f[5]))
            if rows:need(rows[-1]["bank"]==v["raw"],"power retention")
            rows.append(v)
            continue
        if f[0]=="age":
            k,approval,expiry=map(int,f[1:]);need(k==n,"marker");continue
        idx,votes,commands,signaled,raw,count,where,start,repeat,prior=map(int,f[1:])
        need(idx==n and count<=1 and repeat<0 and (not count or start-approval>=18),line)
        if keep:need(len(rows)==len(seq) and sum(z["expiry"] for z in rows)==int(expiry>=0),"story")
        expected=target
        if style==0 or style==1:
            if group in ("allocation","reads"):
                expected=target if extra<=7 else 0
                need((expiry>=0)==(extra>7),(group,key,expiry))
            elif group=="owner":expected=target if int(key.split("/")[1])<=5 else 0
            elif group=="veto":expected=target if key.endswith("/1") else 0
            else:
                scene=key.split("/")[1]
                expected=(9-target if scene in ("early_loss","pending_cut") else target if scene in
                          ("plain","limit","fixture","earliest","twice","clock") else 0)
            need(where==expected and count==int(expected!=0),(style,group,key,expected,where,line,approval,expiry))
            if count:
                need(18<=start-approval<=25 and expiry<approval,(style,key,expiry,start,approval))
                if group!="story" or key.split("/")[1] not in ("twice","early_loss","pending_cut"):
                    need(start-approval==18+extra,(style,key,start,approval,extra))
        if keep:
            stories[key]=dict(rows=rows,result=[votes,commands,signaled,raw,count,where,start,prior,approval,expiry])
        c=grouped.setdefault(group,Counter())
        c["tests"]+=1;c["starts"]+=count;c["late"]+=int(count and start-approval>25);c["expired"]+=int(expiry>=0)
        c["at_limit"]+=int(count and start-approval==25)
        edges.append([approval,expiry,raw,start,where]);n+=1;rows=[]
    need(done and n==len(items),"coverage")
    return dict(totals={k:dict(v) for k,v in grouped.items()},stories=stories,edges=edges)
def compare(tests):
    a=tests["compact"];b=tests["elapsed"]
    need(a["edges"]==b["edges"] and a["totals"]==b["totals"],"deadlines")
    for name,story in a["stories"].items():
        ref=b["stories"][name]
        for left,right in zip(story["rows"],ref["rows"],strict=True):
            need(all(left[k]==right[k] for k in left if k not in ("credit","cost")),name)
    for name,scene,delay in [("one_tick","retry",26),("renew","renew",34),("unbounded","hung",66)]:
        for w in (1,2):
            x=tests[name]["stories"][f"{w}/{scene}"]["result"]
            need(x[4] and x[6]-x[8]==delay,(name,x))
def main(out):
    out.mkdir();items=list(cases())
    with tempfile.TemporaryDirectory(prefix="seal-wait-") as wd:
        d=Path(wd);files=assemble(d)+["bench.sv"]
        (d/"bench.sv").write_text(fixture())
        (d/"commands.txt").write_text(vectors(items))
        data={}
        for style,name in enumerate(NAMES):
            execute(d,"iverilog","-g2012","-s","ink_trial",f"-Pink_trial.STYLE={style}","-o","sim",*files)
            p=execute(d,"vvp","sim",timeout=92);(out/(name+".txt")).write_text(p)
            data[name]=z=judge(p,style,items)
            print(name,z["totals"]["allocation"],z["totals"]["story"],flush=True)
        compare(data)
        save(out/"runs.json",dict(inputs=pins(d,files+["commands.txt"]),trials=len(items),totals={k:v["totals"] for k,v in data.items()}))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
