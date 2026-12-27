"""Test previous boundary owners plus opposite sides of each public jump."""
from exact import sources,old,sys,json,REPLAY,Path,tempfile,load_test
baseline=load_test("edges")
PAST=old.HERE

COLLECT=baseline.COLLECT+"""
        if(s.kind==Aligned && s.x==127){
            if(s.t==17 && s.y==419)before={cursor,end};
            if(s.t==18 && s.y==0)after={cursor,end};
            if(s.t==37 && s.y==0)overflow={cursor,end};
        }
"""
EXTRA=baseline.EXTRA+r"""
    need(before.start && before.end==after.start && overflow.start,"new packing witnesses");
    extra("last tray 17",before.start);
    extra("first tray 18",after.start);
    std::cout<<",";bench.trial("reserved tray 37",overflow.start,false);
"""


def test(tmp, style):
    bits,lanes=33,1
    stream=next(v for v in streams if v["style"]==style)
    tmp.mkdir()
    files = sources(style,tmp/"source",True) + [old.PREV/f for f in old.EARLIER]
    s = (PAST/"reserved.cpp").read_text(encoding="utf8")
    s = old.patch(s,"steps==420",f"steps=={REPLAY}")
    s = old.patch(s,"clock<1000000","clock<150000")
    s = old.patch(s,"U cursor=1;","Interval one,two,fixed,clip,seven,excluded,shortrow,reduce,cap,before,after,overflow; U cursor=1;")
    s = old.patch(s,"cursor=end;",COLLECT+"        cursor=end;")
    marker = 'std::cout<<"]}'
    tags={v["tag"]:v for v in stream["packets"]}
    late=old_spare["id"]
    latest=tags[12]["id"]
    old.need(late!=latest,"exercise both different positions")
    other=tags[13 if bits==32 else 14]["id"]
    probes=f"""
    extra("last live spare",{late}ULL);
    extra("packed spare",{latest}ULL);
    extra("deep row",{other}ULL);
    """
    for case in phases:
        p=case["witness"]
        for end in ["left","right"]:
            probes+=f'    extra("{case["style"]} {end}",{p[end+"_id"]}ULL);\n'
    for name,key,position in (("replay",late,old_spare["deepest"]),("packed",latest,tags[12]["deepest"])):
        for i in (0, position-1, REPLAY-2, REPLAY-1):
            probes+=f'    std::cout<<",";bench.trial("{name} glitch {i}",{key}ULL,false,{i});\n'
    s=old.patch(s,marker,EXTRA+probes+"    "+marker)
    driver = tmp/"source"/"edges.cpp"
    driver.write_text(s,encoding="utf8")
    unit = old.build(tmp,bits,"first_light",list(map(str,files+[driver])))
    out = old.json.loads(old.run(tmp,unit))
    trials = out["trials"]
    old.need(len(trials)==37, "probe count")
    old.need(len({v["match"] for v in trials[:3]})==1, "long group")
    old.need(len({v["decision"]-v["live"] for v in trials})==1, "failure deadline")
    left,right = [v for v in trials if v["test"].startswith("pair ")]
    old.need(left["id"] + 1 == right["id"] and left["match"] == right["match"], "mirror crossing")
    old.need(max(v["decision"] for v in trials)+9 < 65536, "public deadline")
    chosen={t["test"]:t for t in trials}
    old.need(chosen["last tray 17"]["match"]+1==chosen["first tray 18"]["match"],"band crossing")
    for case in phases:
        a,b=[chosen[case["style"]+" "+side] for side in ("left","right")]
        old.need(a["id"]+1==b["id"] and a["match"]<b["match"],"jump boundary")
    print("PASS",style,bits,lanes,len(trials),"probes, mirror edge",left["id"],right["id"],flush=True)
    return dict(out,lanes=lanes)


if __name__=="__main__":
    runs=json.loads(Path(sys.argv[1]).read_bytes())
    streams=[dict(runs["scan"],style="exact")]
    phases=json.loads(Path(sys.argv[2]).read_bytes())
    previous=json.loads(Path(sys.argv[3]).read_bytes())
    old_spare=next(v for v in previous[0]["packets"] if v["tag"]==12)
    with tempfile.TemporaryDirectory(prefix="room-extra-") as td:
        result=test(Path(td)/"exact","exact")
    if len(sys.argv)==5:
        with open(sys.argv[4],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
