"""Compare full panel histories even when no reader edge occurs."""
from press_root import *
from press_probe import vectors,parse,commands,bench
from ink_cases import route
from collections import Counter
from itertools import product
def cases():
    # Address, pause location in reader schedule, length, excursion, offset.
    for w in (1,2):
        for point in (24,25,26,27,28,31,43,44):
            for name in ("late","held","wrong_held","invalid_held","dark_held","key","sample","wrong",
                "other","selected","observer","draft","owner","replace","reset","work"):
                for n in (1,3,5,6,14):
                    for index in sorted({0,n-1}):
                        kept=(point in (24,25,26,27,44) and n==1 and name in ("late","held","wrong_held",
                           "invalid_held","dark_held","sample","wrong","observer","draft","selected"))
                        yield ("pause",(w,point,n,name,index),commands(w,point,n,name,index),int(kept))
        for n in range(10):
            for kind in ("late","held","wrong_held"):
                yield ("review",(w,26,n,kind,0),commands(w,26,n,kind),1)
        for n in (0,5,6,7,13,14):
            for extra in (0,3,7,8):
                for last in (0,1):
                    yield ("write",(w,27,n,"veto" if last else "late",extra),commands(w,27,n,"late",extra=extra,late=last),0)
        for name in ("wrong_held","invalid_held","dark_held","owner","selected","late"):
            d=commands(w,26,1,name)
            d[26]["edges"]=0
            yield ("gap",(w,26,1,name,0),d,1)
        for point in (26,44):
            yield ("long",(w,point,96,"late",0),commands(w,point,96,"late"),1)
def read(s,items,mode):
    rr=parse(s,(0,0),items);panels={};summary=Counter()
    for l in s.splitlines():
        if l.startswith("panel "):
            i,j,*v=map(int,l.split()[1:])
            rows=panels.setdefault(i,[])
            need(len(rows)==j and len(v)==10,"panel")
            rows.append(v)
    table={}
    for i,((group,m,stim,keep),r) in enumerate(zip(items,rr,strict=True)):
        w,point,n,name,j=m
        q=r["start"];ss=r["press"]>=0
        p=panels.get(i,[])
        need(len(p)==len(r["pins"]) and q==r["transitions"] and q<=1,"coverage")
        key="/".join(map(str,(group,*m)))
        need(key not in table,key)
        if q:need(ss and r["bank"]==(15 if w==1 else 113),(mode,key))
        if mode=="local":
            if group=="review":
                ok=n<=5 and (n==0 or name=="late")
                need(ss==ok and q==int(ok) and (r["bank"]!=0)==ok,(key,r["bank"],q))
            if group=="write":
                ok=name=="late" and j<=7 and 18+j+n<=31
                need(ss and q==int(ok),(key,q))
            if group=="pause":
                if point<=26:
                    if name in ("held","wrong_held","invalid_held","dark_held","sample","key","selected",
                                "observer","owner","replace","reset") or n>=6 or (point>=25 and name=="wrong"):
                        need(not ss and not q and not r["bank"],(key,"before",q,ss))
                else:
                    if name in ("wrong","wrong_held","invalid_held","dark_held","sample","selected","observer",
                                "owner","replace","reset") or n>13:need(not q,(key,"after"))
                if name in ("draft","late","other"):need(q==int(n<=(5 if point<=26 else 13)),(key,"steady"))
            if group=="gap":
                need(q==int(name in ("wrong_held","invalid_held","late")),(key,"subsample"))
            if ss and keep:
                j=r["press"];sample=p[j];prior=p[max(k for k in range(j) if stim[k]["edges"]!=0)]
                need(not prior[3] and prior[1]==prior[2]==sample[1]==sample[2]==route(w)
                 and sample[3:8]==[1,1,1,1,1] and sample[0]==3,(key,"press"))
            if group=="long":need(not q and ss==(point==44),key)
        summary["cases"]+=1;summary["votes"]+=int(ss);summary["lights"]+=q
        summary["marked"]+=int(r["bank"]!=0)
        table[key]=dict(id=i,press=r["press"],start=r["first"],bank=r["bank"],panel=p,
           pins=r["pins"])
    return dict(summary),table
def compare(all_data):
    for w in (1,2):
        for tag,point,n,name,good,bad in [
            ("old",26,1,"wrong_held",0,1),("held",26,1,"held",0,1),
            ("stopped_age",26,6,"late",0,1),("late_view",26,1,"wrong",0,1),
            ("forgot_seal",44,1,"wrong",0,1),("reject_pause",26,1,"late",1,0)]:
            key=f"pause/{w}/{point}/{n}/{name}/0"
            a,b=all_data["local"][key],all_data[tag][key]
            need((a["start"]>0,b["start"]>0)==(bool(good),bool(bad)),(key,tag))
        for name in ("local","old"):
            plain=all_data[name][f"pause/{w}/26/1/late/0"]
            helper=all_data[name][f"pause/{w}/26/1/draft/0"]
            need(plain["pins"]==helper["pins"] and plain["panel"][26][-1]!=helper["panel"][26][-1],"suggestion")
            good=all_data[name][f"pause/{w}/26/1/late/0"]
            wrong=all_data[name][f"pause/{w}/26/1/wrong_held/0"]
            need((good["start"],wrong["start"])==(45,45 if name=="old" else -1),"pair")
            if name=="old":
                need([row for row in good["panel"] if row[6]]==[row for row in wrong["panel"] if row[6]],"matched")
                need(good["pins"]==wrong["pins"],"projection")
def main(out):
    out.mkdir();items=list(cases());v=vectors(items);stats={};data={};versions={}
    print(len(items),"schedules",flush=True)
    for mode in MODES:
        with tempfile.TemporaryDirectory(prefix="when-press-") as tmp:
            d=Path(tmp);files=assemble(d,mode)+["fixture.sv"]
            (d/"fixture.sv").write_text(bench());(d/"commands.txt").write_text(v)
            execute(d,"iverilog","-g2012","-s","edge_trial","-o","sim",*files)
            log=execute(d,"vvp","sim",timeout=75)
            (out/(mode+".txt")).write_text(log)
            stats[mode],data[mode]=read(log,items,mode)
            versions[mode]=pins(d,files+["commands.txt"])
            print(mode,stats[mode],flush=True)
    compare(data)
    save(out/"result.json",dict(versions=versions,totals=stats))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
