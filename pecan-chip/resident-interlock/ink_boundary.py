"""Witnesses outside the 'no adjacent read errors' contract.
Use the same controller. The fixture must allow observing a false seal.
"""
from ink_root import *
from ink_cases import bench,hold,order,first,lead,route,vectors,unpack
from ink_run import digest
from ink_codes import inspect,path
def fault_cases(w):
    for who in (1,2):
        mate=3-who
        endpoints=order(w,who)
        wanted=endpoints[-1]
        pos=len(lead(who))+4*(len(endpoints)-1)+1
        for length in (1,2,3):
            s=first(w,who)
            s[pos-3][1]["drop"]=1
            for j in range(length):s[pos-2+j][1]["corrupt"]=wanted^endpoints[-2]
            yield "adjacent",f"{who}/{length}",s,(endpoints[-2],int(length==3),int(length>=2)),True
        # Every read after a skipped first mark hides precisely that mark.
        s=first(w,who)
        j=len(lead(who))+2
        s[j][1]["drop"]=1
        for _,row in s[j+1:]:row["corrupt"]=endpoints[1]
        yield "skipfirst",str(who),s,(wanted^endpoints[1],1,1),True
        s=first(w,who)
        s[pos-3][1]["drop"]=1
        for j in range(3):s[pos-2+j][1]["corrupt"]=wanted^endpoints[-2]
        retry=first(w,mate)
        for _,row in retry:row["corrupt"]=endpoints[1] if w!=2 else 0
        extra=w!=5
        yield "twice",str(who),s+retry,(endpoints[-2]|(order(w,mate)[-1] if extra else 0),1+extra,1+extra),True
        if w>2:
            # One real mark survives the cut. An uninterrupted series of
            # false-zero reports conceals the earlier attempt from the reader.
            s=first(w,who)[:len(lead(who))+3]
            retry=first(w,mate)
            for _,row in retry:row["corrupt"]=endpoints[1]
            yield "remnant",str(who),s+retry,(endpoints[1]|order(w,mate)[-1],1,1),True
def fixture():
    body=bench()
    start=body.index("                        if(FAULT==0 && !rollback")
    end=body.index("                        if(starts==0)",start)
    return body[:start]+"                        // Observe false durability in the stress model.\n"+body[end:]
def score(s,w):
    trials=list(fault_cases(w));n=0;raw=[];stories={}
    for line in s.splitlines():
        f=line.split()
        if not f or f[0] not in ("edge","result","PASS"):continue
        if f[0]=="PASS":need(f[1:]==[str(w),"0",str(n)],"end");continue
        group,name,seq,want,_=trials[n]
        if f[0]=="edge":
            tag,i,bits,bank,output=f[1:];q=unpack(bits,w)
            need(int(i)==len(raw) and int(tag)==n,"edge")
            row=seq[int(i)][1]
            mask=row.get("corrupt",0)
            need(mask.bit_count()<=1 and q["raw"]^mask==q["reading"],"fault budget")
            need(q["raw"] & int(bank)==q["raw"],"erased cell")
            if raw:need(raw[-1][1]==q["raw"],"persistence")
            raw.append([q["reading"],int(bank),int(output),q["durable"],q["program_bit"],q["storage_stage"]])
        elif f[0]=="result":
            tid,y,pulses,closed,bank,starts,mask,first_out,second,prefix=map(int,f[1:])
            need((bank,starts,closed)==want and tid==n and len(raw)==len(seq),(group,name,w,want,f))
            need(sum(bool(x[2]) for x in raw)==starts and sum(x[3] for x in raw)==closed,"counts")
            stories[group+"/"+name]=dict(stats=list(map(int,f[2:])),signals=raw)
            n+=1;raw=[]
    need(n==len(trials) and not raw,"complete")
    return stories
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="adjacent-") as temp:
        d=Path(temp);files=assemble(d)+["bench.sv"]
        (d/"bench.sv").write_text(fixture());results={}
        for w in (2,3,5):
            stim=vectors(list(fault_cases(w)))
            (d/"commands.txt").write_text(stim)
            execute(d,"iverilog","-g2012","-s","ink_trial",f"-Pink_trial.W={w}","-o","sim",*files)
            s=execute(d,"vvp","sim");(out/f"width{w}.txt").write_text(s)
            cases=score(s,w);results[str(w)]=dict(input=digest(stim),cases=cases)
            print(w,[(k,v["stats"][3:6]) for k,v in cases.items() if k.endswith("1") or k=="adjacent/1/3"])
        old=results["5"]["cases"]["adjacent/1/3"]["stats"]
        need(old[3]==6 and old[4]==1 and (old[3]^4)==(0^2),"shared readout")
        save(out/"result.json",dict(files=pins(d,files),results=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
