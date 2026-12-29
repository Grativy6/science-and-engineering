"""Read only the two physical socket outputs, leaving all prior traces intact."""
from lampname_root import *
import secrets,json
def challenges(items):
    values=[secrets.token_hex(16) for _ in items]
    check(values,len(items));return values
def check(values,n):
    need(len(set(values))==len(values)==n and all(len(bytes.fromhex(v))==16 and int(v,16) for v in values),"fresh turns")
def reference(items):
    return previous_run.read(text(previous.ROOT/"trials/output.txt"),items)
def parse(raw,items,nonce):
    check(nonce,len(items))
    existing=reference(items)
    need(previous_run.read(raw,items)==existing,"old histories changed")
    trace=[[] for _ in items]
    for line in raw.splitlines():
        if line.startswith("origin "):
            _,i,t,v,r,name,va,sa,vb,sb=line.split()
            trace[int(i)].append((int(t),int(v),int(r),int(name),int(va),int(sa,16),int(vb),int(sb,16)))
    result={}
    for i,(m,_) in enumerate(items):
        key=m["key"];w=m["w"];old=existing[key]
        need([p[0] for p in trace[i]]==[560,940,1000,1180],key)
        pick,fire,seen,last=trace[i]
        need(pick[1]==int(old["vote"]==560) and fire[2]==old["asked"],(key,pick,fire))
        need(not pick[1] or pick[3]==w,"name on vote")
        need(not fire[2] or fire[3]==w,"name on request")
        ready=bool(old["asked"] and not m["halt"] and m["link"]!=8)
        need(seen[4:]==last[4:] and seen[4]==seen[6]==ready and
             not any(p[4] or p[6] for p in (pick,fire)),(key,seen,last,ready))
        local=[]
        if ready:
            for who,value in [(1,seen[5]),(2,seen[7])]:
                pins=[[t,int(bool(mask&who))] for t,mask in old["saw"]]
                # A transition on the other lamp does not touch this pickup.
                p=[];level=0
                for t,x in pins:
                    if x!=level:p.append([t,x]);level=x
                c1=previous_run.optical_code(p,640);c2=previous_run.optical_code(p,960)
                code=7 if c1!=c2 else c1
                drive=any(mask==(1 if who==1 else 8) for _,mask in old["edges"])
                body=8*drive+code
                want=(((int(nonce[i],16)*4+w)*4+who)*32+body)
                need(value==want,(key,who,value&31,body))
                local.append(format(value,"035x"))
        result[key]=dict(id=i,target=w,arm=pick[1],request=fire[2],nonce=nonce[i],local=local)
    return result
def run(out,items,nonce):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="lamp-pair-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items,nonce))
        execute(d,"iverilog","-g2012","-s","lampname_trial","-o","sim",*files)
        raw=execute(d,"vvp","sim",timeout=145)
        (out/"origin.txt").write_text("\n".join(l for l in raw.splitlines() if l.startswith("origin "))+"\n")
        save(out/"turns.json",nonce)
        rows=parse(raw,items,nonce)
        stripped="\n".join(l for l in raw.splitlines() if not l.startswith("origin "))+"\n"
        # Adding probe lines moves only the simulator's $finish source line.
        old=text(previous.ROOT/"trials/output.txt")
        norm=lambda s:__import__("re").sub(r"(?m)^test\.sv:\d+: \$finish", "test.sv: $finish",s)
        if norm(stripped)!=norm(old):
            (out/"changes.txt").write_text(str([(a,b) for a,b in zip(stripped.splitlines(),old.splitlines()) if a!=b][:4]))
        need(norm(stripped)==norm(old),"earlier full stream")
        print("Simulator footer",old.splitlines()[-1],stripped.splitlines()[-1])
        save(out/"capture.json",dict(inputs=pins(d,files+["events.txt"]),prior=digest(stripped),trace=sha(out/"origin.txt")))
        print("PASS",len(rows),"preserved histories",sum(len(r["local"]) for r in rows.values()),"statements")
        return rows
if __name__=="__main__":
    items=list(previous_run.cases())
    run(Path(sys.argv[1]).resolve(),items,challenges(items))
