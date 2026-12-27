"""Preserve the earlier probes and add the deepest occupied positions per type."""
from harvest import sources, old, sys, Path, tempfile, REPLAY
PAST=old.HERE
# Retain the previous driver and append probes to its independent block walk.
COLLECT = """
        if(s.kind==Spare){
            if(s.p==2 && s.x==4 && s.w==2 && s.y==0)one={cursor,end};
            if(s.p==2 && s.x==4 && s.w==2 && s.y==2)two={cursor,end};
            if(s.p==2 && s.x==4 && s.w==4 && s.y==0)fixed={cursor,end};
            if(s.p==2 && s.x==6 && s.w==248 && s.y==0)clip={cursor,end};
            if(s.p==1 && s.x==14 && s.w==8 && s.y==13)seven={cursor,end};
            if(s.p==1 && s.x==14 && s.w==8 && s.y==7)excluded={cursor,end};
            if(s.p==1 && s.x==6 && s.w==247 && s.y==2)shortrow={cursor,end};
        }
        if(s.kind==Aligned && s.x==127 && s.t==5 && s.y==419)reduce={cursor,end};
        if(s.kind==Aligned && s.x==127 && s.t==37 && s.y==419)cap={cursor,end};
"""

EXTRA = """
    need(one.start && two.start && fixed.start && clip.start && seven.start &&
         shortrow.start && reduce.start && cap.start && (bool(excluded.start)==!slim),"probe coverage");
    need(one.end-one.start==two.end-two.start && one.end==two.start,"paired blocks");
    auto extra=[&](const char* name,U id){
        std::cout<<",";
        bench.trial(name,id,true);
    };
    extra("pair left final",one.end-1);
    extra("pair right first",two.start);
    extra("self mirror",fixed.start);
    extra("clipped partner",clip.end-1);
    extra("seven survivor",seven.end-1);
    if(!slim)extra("general partner",excluded.start);
    extra("short dense tail",shortrow.end-1);
    extra("reduced period phase 419",reduce.start);
    extra("capped period phase 419",cap.start);
"""


def test(tmp,stream,previous):
    bits,lanes=32,1
    tmp.mkdir()
    files = sources(tmp/"source",True) + [old.PREV/f for f in old.EARLIER]
    s = (PAST/"reserved.cpp").read_text(encoding="utf8")
    s = old.patch(s,"steps==420",f"steps=={REPLAY}")
    s = old.patch(s,"clock<1000000","clock<65536")
    s = old.patch(s,"U cursor=1;","Interval one,two,fixed,clip,seven,excluded,shortrow,reduce,cap; U cursor=1;")
    s = old.patch(s,"cursor=end;",COLLECT+"        cursor=end;")
    marker = 'std::cout<<"]}'
    tags={v["tag"]:v for v in previous["packets"]}
    here={v["tag"]:v for v in stream["packets"]}
    late=tags[12]["id"]
    other=tags[13 if bits==32 else 14]["id"]
    probes=f"""
    extra("last live spare",{late}ULL);
    extra("deep row",{other}ULL);
    """
    if bits==32:
        for tag in (14,15):
            probes+=f'    extra("last live tag {tag}",{tags[tag]["id"]}ULL);\n'
    for i in (0, tags[12]["deepest"]-1, REPLAY-2, REPLAY-1):
        probes+=f'    std::cout<<",";bench.trial("replay glitch {i}",{late}ULL,false,{i});\n'
    for tag in (9,10,12,13,14,15):
        key=here[tag]["id"]
        n=here[tag]["deepest"]
        old.need(key and 0<n<=REPLAY,"empty class")
        probes+=f'    extra("new tag {tag}",{key}ULL);\n'
        probes+=f'    std::cout<<",";bench.trial("changed tag {tag}",{key}ULL,false,{n-1});\n'
    s=old.patch(s,marker,EXTRA+probes+"    "+marker)
    driver = tmp/"source"/"edges.cpp"
    driver.write_text(s,encoding="utf8")
    unit = old.build(tmp,bits,"first_light",list(map(str,files+[driver])))
    out = old.json.loads(old.run(tmp,unit))
    trials = out["trials"]
    old.need(len(trials)==34, "probe count")
    old.need(len({v["match"] for v in trials[:3]})==1, "long group")
    old.need(len({v["decision"]-v["live"] for v in trials})==1, "failure deadline")
    left,right = [v for v in trials if v["test"].startswith("pair ")]
    old.need(left["id"] + 1 == right["id"] and left["match"] == right["match"], "mirror crossing")
    old.need(max(v["decision"] for v in trials)+9 < 65536, "public deadline")
    print("PASS",bits,lanes,len(trials),"probes, mirror edge",left["id"],right["id"],flush=True)
    return dict(out,lanes=lanes)


if __name__=="__main__":
    streams=old.json.loads(Path(sys.argv[1]).read_bytes())
    previous=old.json.loads(Path(sys.argv[2]).read_bytes())[0]
    with tempfile.TemporaryDirectory(prefix="mirror-edge-") as root:
        data=test(Path(root)/"compact",streams,previous)
    if len(sys.argv)==4:
        with open(sys.argv[3],"x",encoding="utf8") as out:
            old.json.dump(data,out,indent=1)
