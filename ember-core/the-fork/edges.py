"""Repeat earlier exact IDs, then challenge both sides of the new cut."""
from lane import Path,HERE,old,need,REPLAY,sources,read,change,sys,json,both


def verify(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    code=read(old.HERE/"reserved.cpp").split("int main(){")[0]
    code=change(code,"int glitch=-1","int glitch,int exchange,U split")
    code=change(code,"else d.saved=id;","""else d.saved=id;
            if(int(clock)+1==exchange)d.saved=id<split?split:split-1;""")
    code=change(code,"steps==420 && captured","steps==7424 && (captured!=0)==(id>=1 && id<=(slim?4201456087ULL:7433170327ULL))")
    code=change(code,"clock<1000000","clock<32768")
    path=src/"check_edge.cpp"
    path.write_text(code+read(HERE/"boundaries.cpp"),encoding="utf8")
    r=scans[bits-32]
    before=old_edges[bits-32]
    split,first=r["split"],r["first_high"]
    probes=[]
    def add(label,key,live,glitch=-1,exchange=-1):
        probes.append((label,key,int(live),glitch,exchange))
    for v in before["trials"]:
        name=v["test"]
        glitch=-1
        if name=="changed-during-replay":
            glitch=418
        if "glitch " in name:
            glitch=int(name.split()[-1])
        if name.startswith("changed tag "):
            tag=int(name.split()[-1])
            glitch=next(t["deepest"]-1 for t in old_streams[bits-32]["packets"] if t["tag"]==tag)
        add(name,v["id"],v["live"],glitch)
    for name,key,good in (("last lower",split-1,True),("first upper",split,first==split),
                         ("first valid upper",first,True),("blank",0,False),("past end",r["positions"]+1,False)):
        add(name,key,good)
    for group in r["packets"]:
        if not group["groups"]:continue
        tag=group["tag"]
        add("deep "+str(tag),group["id"],-1)
        add("deep fault "+str(tag),group["id"],False,group["deepest"]-1)
    for key,side in ((split-1,"lower"),(first,"upper")):
        for when in [2,r["walk_done"]-1,r["walk_done"]+1,r["walk_done"]+REPLAY,r["walk_done"]+REPLAY+3]:
            add("replace "+side+" "+str(when),key,False,-1,when)
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[path])))
    data=str(len(probes))+" "+str(split)+"\n"+"".join("%d %d %d %d\n"%entry[1:] for entry in probes)
    out=json.loads(old.run(tmp,unit,data=data))
    for v,(name,id_,live,glitch,exchange) in zip(out,probes,strict=True):
        need(v["id"]==id_ and (live<0 or v["live"]==live),name)
        v["test"]=name
        if exchange>0:
            v["exchange"]=exchange
        if glitch>=0:
            v["glitch"]=glitch
    need(len({v["decision"]-v["live"] for v in out})==1,"variable timing")
    need(max(v["decision"] for v in out)+9<32768,"deadline")
    print("PASS",bits,len(out),"boundary loads, previous IDs, deepest owners, holes and exchanges",flush=True)
    return dict(bits=bits,trials=out)


if __name__=="__main__":
    scans,compact,general,compact_layout,general_layout=[
        json.loads(Path(sys.argv.pop(1)).read_bytes()) for i in range(5)]
    old_edges=[compact,general]
    old_streams=[compact_layout,general_layout["scan"]]
    both(verify)
