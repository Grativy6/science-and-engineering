"""Reconstruct transmitted and delayed words, then compare votes and release."""
from stamp_root import HERE,setup,execute,save,need,pins
from pathlib import Path
import tempfile,sys
from collections import Counter
CONFIG={"five":(1,0,0),"six":(2,0,0),"fold":(1,1,0),"split":(1,2,0),"ignore":(1,3,0),"async":(1,0,1)}
def encode(card,t,k,m):
    value={0:0,1:1,2:2,4:3,8:5,16:6,32:7}.get(card,4)
    tag=(t%(1<<k))<<3
    parity=1^((value+(0 if m==2 else tag)).bit_count()&1)
    return value+parity*(8 if m==1 else 8<<k)+(0 if m==1 else tag)
def integrity(packet,t,k,m):
    if m==1:return packet.bit_count()%2!=t%2
    if m==3:return packet.bit_count()%2==1
    phase=t%(1<<k)
    ok=packet>>3 & ((1<<k)-1)==phase
    return ok and (packet^(phase<<3 if m==2 else 0)).bit_count()%2==1
def parse(log,name):
    k,m,raw=CONFIG[name]
    n=1<<k
    keys=set();counts=Counter();details={};done=False
    for line in log.splitlines():
        label,*tok=line.split()
        if label not in ("begin","frame","end","cut","trial","PASS"):continue
        z=list(map(int,tok))
        if label=="trial":
            i,extra,slot,delay,f,swap,sent,msg,packet,ok,y,w,r,y2,r2=z
            key=tuple(z[:6])
            need(not raw and not m and 0<=i<6 and 0<=extra<n and 0<=slot<7 and
                 0<=delay<n and f in [0]+[1<<b for b in range(k+4)] and swap in (0,1) and key not in keys,key)
            keys.add(key)
            s=slot+(extra if slot>=3 else 0)
            card=1<<i
            now=1<<((i+2)%6) if swap else card if s>=2 else 0
            prev=now if delay==0 else card if s-delay>=2 else 0
            need(sent==encode(now,13+s,k,m) and msg==encode(prev,13+s-delay,k,m),key)
            need(msg^f==packet and ok==integrity(packet,13+s,k,m)==(f==delay==0),key)
            original=not swap or slot in (0,6)
            data=slot==6 or ok and original
            need(y==w==int(slot>3 or data) and r==(int(data)<<i),key)
            need(y2==int(slot>3 or original) and r2==(int(original)<<i),key)
            counts["trials"]+=1
            counts["faults"]+=int(not ok)
            counts["both"]+=int(delay>0 and f!=0)
            counts["starts"]+=int(bool(r))
            counts["silent_spend"]+=int(w and not r)
            counts["extra"]+=int(r and not r2)
        elif label=="begin":
            j,i,press,spot,age,mask=z
            need(i==0 and j==len(details),z)
            rows=[];prior=[];cut=[]
        elif label=="frame":
            step,phase,card,show,sent,msg,packet,ok,button,y,w,r,y2,w2,r2,ev,ev2,journal,owner,pulse,delay,f,hold,helper,t=z
            need(step==len(rows) and t==14+step+(18 if prior else 0),z)
            need(sent==encode(card,13+step,k,m) and packet==msg^f and ok==integrity(packet,13+step,k,m),z)
            need(msg==(prior[-1][4] if hold else rows[step-delay][4] if delay else sent),z)
            need(hold==(j==4 and bool(prior) and step==spot) and helper==(step>=2),z)
            need(button==(step==press and (j!=4 or bool(prior))),z)
            need(owner==(j!=7 or step!=spot) and pulse==(j in (5,6) and step==spot),z)
            rows.append(z)
        elif label=="cut":
            need(j==4 and len(rows)==4 and z==[17,rows[-1][4],0x1401] and
                 not any(any(row[8:15]) for row in rows),"prior state")
            prior=rows;rows=[];cut=z
        elif label=="end":
            num,y,w,r,y2,w2,r2,journal,glitches,elapsed=z
            need(j==num and len(rows)==press+5 and sum(row[8] for row in rows)==1,z)
            need([sum(row[x] for row in rows) for x in range(9,15)]==z[1:7],z)
            need(journal==(0x11402 if w else 0x01401) and elapsed==(18 if prior else age),z)
            need(rows[spot][20:22]==[age,mask] and rows[spot][2]==(4 if j in (1,2,3,4) else 1),z)
            vote=j not in (1,2) or (j==1 and m==3) or (j==2 and m in (1,2))
            fire=vote and not raw and j not in (5,7) and (m==3 or j not in (8,9))
            direct=j not in (1,2,3,4)
            need(y==w==vote and r==fire and y2==w2==direct and r2==(direct and j not in (5,7)),(name,z))
            if j==0 and m!=3:need(glitches>=1,"missing transition control")
            if j==4:
                # The resumed gate has the exact same ordered inputs as in
                # the legitimate control, despite the physical card change.
                ordinary=details[0]["rows"]
                for a,b in zip(ordinary,rows,strict=True):
                    need([a[u] for u in (0,1,3,6,7,8,9,10,11,15,17,18,19,23)]==
                         [b[u] for u in (0,1,3,6,7,8,9,10,11,15,17,18,19,23)],"restart view")
            details[j]=dict(rows=rows,prior=prior,cut=cut,spot=spot,press=press,result=z[1:])
        elif label=="PASS":
            need(z==[k,m,raw,len(keys)] and not done,"completion");done=True
    need(done and len(details)==10 and len(keys)==(0 if m or raw else 84*n*n*(k+5)),name)
    return dict(counts=dict(counts),stories=list(details.values()))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="stamp-io-") as wd:
        d=Path(wd);files=setup(d,[HERE/"stamp_test.sv"])+["stamp_test.sv"]
        record={}
        for name,(k,m,b) in CONFIG.items():
            execute(d,"iverilog","-g2012","-s","stamp_test",f"-Pstamp_test.K={k}",f"-Pstamp_test.MODE={m}",f"-Pstamp_test.RAW={b}","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=60)
            (out/(name+".txt")).write_text(log)
            record[name]=r=parse(log,name)
            print(name,r["counts"],[a["result"][2] for a in r["stories"]],flush=True)
        save(out/"cases.json",dict(inputs=pins(d,files),data=record))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
