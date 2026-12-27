"""Compare prior owners and opposite private branches under matched controls."""
from paths import HERE,old,read,change,need,sources,both,json,layout,lane
GENERAL=lane.GENERAL


def compare(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    # Extra internal taps are present only on this test top.
    wrapper=src/"top.sv"
    s=change(read(wrapper),"    output wire match_here,","    output wire [6:0] path_probe,output wire idle_probe,output wire match_here,")
    s=change(s,"    wire start=stage==0;","""    assign path_probe={scanner.chosen,phase};
    assign idle_probe=private_done;
    wire start=stage==0;""")
    wrapper.write_text(s,encoding="utf8")
    d=read(GENERAL/"paired.cpp")
    d=d.replace("64815",str(15583 if bits==32 else 14846))
    d=change(d,"i<34000","i<8700")
    d=change(d,"i<59000","i<14000")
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
    d=change(d,"void run(U x,U y,bool same)","void run(U x,U y,bool same,bool across=false)")
    d=change(d,"query(2,3);query(0,HOLD);query(2,3,true);",
        "query(across?3:2,across?0:3);query(0,HOLD);query(across?3:2,across?0:3,true);")
    d=change(d,"        query(2,3);query(0,HOLD);",
        "        query(across?3:2,across?HOLD:3);query(0,HOLD);")
    d=change(d,"need(holds==2&&","need(holds==(across?3:2)&&")
    d=change(d,'    std::cout<<"]',r'''    Profile a0,b0,c0,d0;
    a0.set(1,0,8);a0.set(2,8,8);
    b0.set(2,0,12);b0.set(3,6,6);
    c0.set(1,0,1);c0.set(2,0,0);
    d0.set(1,0,1);d0.set(4,4,4);
    U keys[]={enroll(a0,8,2),enroll(b0,6,3),enroll(c0,1,1),enroll(d0,4,4)};
    for(unsigned i=0;i<4;i++)for(unsigned j=i+1;j<4;j++){
        std::cout<<",";
        Pair test;test.run(keys[i],keys[j],false,true);
        need(test.route_changes && test.drain_changes,"missing route control");
    }
    std::cout<<"]''')
    if bits==32:
        d=d.replace("enroll(","enroll32(")
    (src/"compare.cpp").write_text(d,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[src/"compare.cpp"])))
    pairs=json.loads(old.run(tmp,unit))
    cuts=layout()[bits-32]
    need(len(pairs)==9,"pair count")
    for v,(i,j) in zip(pairs[3:],[(i,j) for i in range(4) for j in range(i+1,4)],strict=True):
        need([sum(x>=cut for cut in cuts) for x in v["ids"]]==[i,j],"wrong routes")
        v["routes"]=[i,j]
    need(all(v["public_differences"]==0 and v["writes"]==1 for v in pairs),"paired behavior")
    print("PASS",bits,"cross-route",pairs[-1],flush=True)
    return dict(bits=bits,pairs=pairs)


if __name__=="__main__":
    both(compare)
