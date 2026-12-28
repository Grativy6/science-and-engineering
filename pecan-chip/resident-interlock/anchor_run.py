"""Lift a complete clock history into two cold boots with two physical slots."""
from anchor_root import *
from ink_cases import first,DEFAULT,route
from seven_root import words,one
from seven_run import FIELDS as common
from collections import Counter,defaultdict
FIELDS=common+[(k,1) for k in "slot wrong_id reload off stop_ref".split()]
def fixture():
    x=text(HERE/"ink_trial.sv")
    x=x[x.index("module ink_trial"):x.index("    ink_top #")]
    x=change(x,"module ink_trial #(parameter integer W=5,FAULT=0);","module row_trial;")
    x=x[:x.index("    reg [4:0] corrupt;")]+"""    reg [6:0] corrupt,queued;
"""+x[x.index("    wire [7:0] draft_a"):]
    x=change(x,"wire occupied=|pending;","wire occupied=|queued;")
    x=change(x,"    wire [W-1:0] program_bit;","")
    extra=change(text(HERE/"anchor_trial.svh"),"parent,first,second,queued;","parent,first,second;")
    return x+change(extra,"DRIVE","{"+",".join(k for k,n in FIELDS)+"}")
def vectors(items):
    parts=[]
    for i,(key,mask,seq,keep) in enumerate(items):
        parts.append(f"{i} {len(seq)} {int(keep)} {mask}")
        for name,row in seq:
            val=0
            for k,n in FIELDS:
                a=row.get(k,DEFAULT.get(k,0))
                need(0<=a<1<<n,(i,name,k))
                val=(val<<n)+a
            parts.append(f"{val:x}")
    return "\n".join(parts)+"\n"
def pair(mask,r,loss,scene="fresh"):
    # An accepted first launch hides at most one missing mark on every
    # read. On the second boot the card is replaced by a blank. A bad
    # read may hide one actual remaining local mark until it is programmed.
    a=first(7,r);w=words(r);bit=0
    if loss>=0:
        bit=w[loss+1]^w[loss];j=29+4*loss
        need(a[j][0]=="ack","phase")
        a[j][1]["drop"]=1
        for _,row in a[j+1:]:row["corrupt"]=bit
    previous=(w[-1]^bit)&mask
    r2=3-r if scene=="mate" else r
    b=first(7,r2);p=words(r2)
    for j,(key,row) in enumerate(b):
        row["slot"]=int(scene!="stay")
        if scene=="cut_root" and j==0:row["reload"]=1
        if scene=="bad_label":row["wrong_id"]=1
        if scene=="no_press":row["button"]=0
        if scene=="helper":row["helper"]=1-row.get("helper",0)
        if scene=="missing_contact":row["contact"]=1
        if scene=="late_stop" and j==44:row["owner_live"]=0
        if scene=="different_owner":row["enrolled"]=218
        if scene in ("fresh","helper","mate","no_press","missing_contact","late_stop","different_owner","bad_label"):
            expected=p[min(4,max(0,(j-26)//4))]
            extra=previous&~expected
            row["corrupt"]=extra & -extra
    need(len(a)==len(b)==47,"period")
    return a+b

def plans(masks=None):
    for mask in (range(128) if masks is None else masks):
        for r in (1,2):
            for loss in (-1,0,1,2,3):
                keep=mask in LAYOUTS.values()
                yield ("sweep",r,loss,"fresh"),mask,pair(mask,r,loss),keep
            if mask not in LAYOUTS.values():continue
            for name in ("stay","no_press","mate","missing_contact","helper","different_owner","bad_label","late_stop","cut_root"):
                yield ("cold",r,-1,name),mask,pair(mask,r,-1,name),True
            for t in range(47):
                a=first(7,r)
                for _,row in a[t:]:row["slot"]=1
                yield ("live",r,t,"changed"),mask,a,t in (28,29,39,44)
            for t in range(47):
                a=first(7,r)
                for _,row in a[t:]:row["helper"]=1-row.get("helper",0)
                yield ("live",r,t,"helper"),mask,a,t in (0,26,44)
def parse(s,items):
    rows=[];results=[];done=False
    for line in s.splitlines():
        f=line.split()
        if not f:continue
        if f[0]=="PASS":
            need(int(f[1])==len(items),"coverage");done=True
        if f[0]=="row":
            t,i,*u=map(int,f[1:])
            need(t==len(results) and i==len(rows) and len(u)==14,"fields")
            rows.append(u)
        if f[0]!="end":continue
        t,mask,votes,commands,starts,rises,first_at,next_at,saved,local,a,b=map(int,f[1:])
        key,home,seq,keep=items[t]
        kind,r,k,case=key
        need(t==len(results) and mask==home and len(rows)==(len(seq) if keep else 0),key)
        need(rises==starts and starts<=2 and not (local&~mask or (a|b)&mask),("strobe",mask,key))
        if rows:
            got=[j for j,x in enumerate(rows) if x[9]]
            need(got==([first_at,next_at][:starts]),"start rows")
            need(sum(x[8] for x in rows)==votes and sum(bool(x[5]|x[6]) for x in rows)==commands,"counts")
            need(all(x[12]==(218 if seq[i][1].get("wrong_id") else 217) for i,x in enumerate(rows)),"label")
        if kind!="live":
            w=words(r);absent=0 if k<0 else w[k]^w[k+1]
            need(saved==(w[-1]^absent)&mask and first_at==44,(mask,key,saved,first_at))
            if kind=="sweep":
                twice=saved.bit_count()<=1
                need(starts==1+twice and next_at==(91 if twice else -1),(key,mask,starts,twice))
                if rows and twice:
                    # Two visually identical full launches. Include sampled
                    # grant reads, program commands and public outputs.
                    need([x[10] for x in rows[:47]]==[x[10] for x in rows[47:]],("match",key,mask))
                    need([x[9] for x in rows[:47]]==[x[9] for x in rows[47:]],"lamp history")
            if kind=="cold":
                must=case=="cut_root" or (case in ("helper","mate") and saved.bit_count()<=1)
                need(starts==1+int(must),(key,mask,starts))
                if starts==2:need(rows[-3][9]==route(3-r if case=="mate" else r),"recipient")
        else:
            if case=="helper" or mask==127:need(starts==1 and first_at==44,(mask,key,"authority"))
            if starts:need(local==(words(r)[-1]&mask),"permanent")
        results.append(dict(votes=votes,commands=commands,starts=starts,first=first_at,
            again=next_at,kept=saved,final=local,card1=a,card2=b,rows=rows));rows=[]
    need(done and len(results)==len(items),"runs")
    return results
def score(items,runs):
    safe=defaultdict(lambda:True);counts=Counter();trace={};connector={}
    for i,((key,mask,seq,keep),r) in enumerate(zip(items,runs,strict=True)):
        kind,dst,k,case=key
        counts[kind]+=1
        if kind=="sweep":
            safe[mask]&=r["starts"]==1
            if r["starts"]==2:counts["twice"]+=1
            if k==-1 and keep:
                connector[mask,dst]=[(j,x[6]) for j,x in enumerate(r["rows"][:47]) if x[6]]
        if kind=="live" and case=="changed":
            counts["hot_pass" if r["starts"] else "hot_stop"]+=1
        if keep:trace[f"{mask}/{dst}/{case}/{k}"]=dict(id=i,**r)
    for m,v in safe.items():
        need(v==all((m&e).bit_count()>=3 for e in (15,113)),("bound",m,v))
    if len(safe)==128:
        need(min(m.bit_count() for m,v in safe.items() if v)==5,"minimum")
        for m in LAYOUTS.values():
            a,b=[connector[m,i] for i in (1,2)]
            need((a==b)==(m in (126,127)),("wire",m))
            for dst in (1,2):
                key=lambda c:f"{m}/{dst}/{c}/-1"
                x=trace[key("fresh")];y=trace[key("helper")]
                need([v[9] for v in x["rows"]]==[v[9] for v in y["rows"]] and
                     any(p[13]!=q[13] for p,q in zip(x["rows"],y["rows"],strict=True)),"draft")
    return dict(totals=dict(counts),safe=sorted(k for k,v in safe.items() if v),
       prices={str(m):[connector[m,i] for i in (1,2)] for m in LAYOUTS.values() if m in safe}),trace

def main(out):
    out.mkdir()
    items=list(plans());v=vectors(items)
    with tempfile.TemporaryDirectory(prefix="home-slot-") as wd:
        d=Path(wd);files=assemble(d,None)+["trial.sv"]
        (d/"trial.sv").write_text(fixture());(d/"commands.txt").write_text(v)
        execute(d,"iverilog","-g2012","-s","row_trial","-o","sim",*files)
        log=execute(d,"vvp","sim",timeout=78)
        (out/"pins.txt").write_text(log)
        recorded,_=score(items,parse(log,items))
        print(recorded,flush=True)
        save(out/"scores.json",dict(inputs=pins(d,files+["commands.txt"]),result=recorded))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
