"""Compare prior owners and opposite private branches under matched controls."""
from lane import HERE,GENERAL,old,read,change,need,sources,both,json


def compare(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    # Extra internal taps are present only on this test top.
    wrapper=src/"top.sv"
    s=change(read(wrapper),"    output wire match_here,","    output wire [4:0] path_probe,output wire idle_probe,output wire match_here,")
    s=change(s,"    wire start=stage==0;","""    assign path_probe=phase;
    assign idle_probe=private_done;
    wire start=stage==0;""")
    wrapper.write_text(s,encoding="utf8")
    d=read(GENERAL/"paired.cpp")
    d=d.replace("64815",str(32547 if bits==32 else 31812))
    d=change(d,"i<34000","i<18000")
    d=change(d,"i<59000","i<29000")
    d=change(d,"    void check(){","""    U route_changes=0,drain_changes=0;
    void check(){
        if(a.path_probe!=b.path_probe)route_changes++;
        if(a.idle_probe!=b.idle_probe)drain_changes++;""")
    d=change(d,'<<",\\"public_differences\\":0}";',
             r'''<<",\"route_differences\":"<<route_changes<<",\"drain_differences\":"<<drain_changes
                 <<",\"public_differences\":0}";''')
    d=change(d,"    Profile p,q;","    Profile p,q,r;")
    d=change(d,"    U x=enroll","""    r.set(2,5,5);r.set(7,15,16);r.same=false;
    U other=enroll(r,5,2);
    U x=enroll""")
    d=change(d,'    std::cout<<"]',r'''    std::cout<<",";
    {Pair ar;ar.run(x,other,false);
        need(ar.route_changes && ar.drain_changes,"branches were not different");}
    std::cout<<"]''')
    if bits==32:
        d=d.replace("enroll(","enroll32(")
    (src/"compare.cpp").write_text(d,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[src/"compare.cpp"])))
    pairs=json.loads(old.run(tmp,unit))
    from divide import prefix
    pivot=prefix(bits)["split"]
    need(len(pairs)==3 and pairs[-1]["ids"][0]<pivot<=pairs[-1]["ids"][1],"wrong routes")
    need(all(v["public_differences"]==0 and v["writes"]==1 for v in pairs),"paired behavior")
    print("PASS",bits,"cross-route",pairs[-1],flush=True)
    return dict(bits=bits,pairs=pairs)


if __name__=="__main__":
    both(compare)
