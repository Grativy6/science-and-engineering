"""Restore prior fixtures, exercise all seams, and interrupt the shortened pass."""
from eight import Path,lane,old,need,REPLAY,sources,read,change,sys,json,both


def verify(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    code=read(old.HERE/"reserved.cpp").split("int main(){")[0]
    code=change(code,"int glitch=-1","int glitch,int exchange,U split")
    code=change(code,"else d.saved=id;","""else d.saved=id;
            if(int(clock)+1==exchange)d.saved=id<split?split:split-1;""")
    code=change(code,"steps==420 && captured","steps==1368 && (captured!=0)==(id>=1 && id<=(slim?4201456087ULL:7433170327ULL))")
    code=change(code,"clock<1000000","clock<8192")
    driver=src/"check_edge.cpp"
    driver.write_text(code+read(lane.HERE/"boundaries.cpp"),encoding="utf8")
    r=scans[bits-32]
    original=old_edges[bits-32]
    prev=old_scans[bits-32]
    split=r["paths"][4]["first"]
    probes=[]
    def add(label,key,live,glitch=-1,exchange=-1):
        probes.append((label,key,int(live),glitch,exchange))
    for v in original["trials"]:
        # Keep all IDs and expected outcomes. Pin late changes to the same
        # relative edge in the new scan or the shorter fixed replay.
        glitch=v.get("glitch",-1)
        if glitch>=REPLAY:
            glitch=max(0,REPLAY-(2304-glitch)) if glitch>=2302 else REPLAY-3
        exchange=v.get("exchange",-1)
        if exchange>2:
            exchange+=r["walk_done"]-prev["walk_done"]
            if exchange>r["walk_done"]+REPLAY:
                exchange+=REPLAY-2304
        add(v["test"],v["id"],v["live"],glitch,exchange)
    for v in r["paths"]:
        name="eight route "+str(v["path"])
        add(name+" first",v["first"],v["first"]==v["live"])
        add(name+" last",v["last"],-1)
        add(name+" valid",v["live"],True)
        for when in (2,r["walk_done"]-1,r["walk_done"]+1,r["walk_done"]+REPLAY,r["walk_done"]+REPLAY+3):
            add(name+" replace "+str(when),v["live"],False,-1,when)
    for group in r["packets"]:
        if not group["groups"]:continue
        tag=group["tag"]
        add("eight tight "+str(tag),group["id"],-1)
        if tag!=12:
            add("eight tight fault "+str(tag),group["id"],False,group["deepest"]-1)
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[driver])))
    data=str(len(probes))+" "+str(split)+"\n"+"".join("%d %d %d %d\n"%row[1:] for row in probes)
    out=json.loads(old.run(tmp,unit,data=data))
    for v,(label,id_,live,glitch,exchange) in zip(out,probes,strict=True):
        need(v["id"]==id_ and (live<0 or v["live"]==live),label)
        v["test"]=label
        if exchange>0:v["exchange"]=exchange
        if glitch>=0:v["glitch"]=glitch
    need(len({v["decision"]-v["live"] for v in out})==1,"decision time")
    need(max(v["decision"] for v in out)+9<8192,"budget")
    print("PASS",bits,len(out),"earlier and current probe cases",flush=True)
    return dict(bits=bits,trials=out)


if __name__=="__main__":
    scans,old_edges,old_scans=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(3)]
    both(verify)