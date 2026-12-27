"""Expand all eight paths in order with the previous independent driver."""
from eight import HERE,layout,old,lane,sources,read,change,both,json,need,REPLAY


def scan(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src,False)
    probe=lane.short.pack.probe(src)
    s=change(read(probe),"    input wire clk,reset_n,start,","""    input wire clk,reset_n,start,
    input wire [2:0] route,output wire drained,""")
    s=change(s,".emit(emit),.item(raw_group)", """.route(route),.drained(drained),
        .seek(1'b0),.window('0),.seek_last(),.seek_value(),.emit(emit),.item(raw_group)""")
    s=change(s,"33'(member)*33'(source.slots)","(group_prefix?33'd0:33'(member))*33'(source.slots)")
    probe.write_text(s,encoding="utf8")
    files.append(probe)
    orig=change(read(lane.short.BASE/"verify.cpp"),"g<=14;","g<=15;")
    code=orig[:orig.index("int main(){")]
    code=change(code,"Vinspect d;", """Vinspect d;
unsigned side=0;
U scans[8]{},pad[8]{},initial[8]{1},end_id[8]{},valid_start[8]{};
void launch();""")
    code=change(code,"    section[d.section]++;", """    if(d.drained){pad[side]++;step();return;}
    section[d.section]++;""")
    code=change(code,"    while(!d.finished){","""    while(true){
        if(d.finished){
            check(d.drained && weight==0,"drain");
            scans[side]=tick;end_id[side]=cursor-1;
            if(side==7)return;
            ++side;initial[side]=cursor;launch();continue;
        }""")
    code=change(code,"    ++counts[s.kind];","""    unsigned region=0;
    if(s.kind==Spare){
        if(s.p==1)region=s.x>=4;
        else region=2+int(s.p>3||(s.p==3&&s.x>60));
    }else if(s.kind==Wide||s.kind==Narrow){
        region=4+int(s.p>5||(slim&&s.p==5&&s.q>6));
    }else if(s.kind==Crate){
        int pivot=slim?4:5;
        region=5+int(s.w>(slim?2:3))+int(s.w>pivot||(s.w==pivot&&s.x>=(slim?122:120)));
    }
    check(region==side,"route order");
    if(legal&&!valid_start[side])valid_start[side]=cursor;
    ++counts[s.kind];""")
    code+=read(HERE/"join.inc")+"\n"+orig[orig.index("    auto print="):]
    driver=src/"check.cpp"
    driver.write_text(code,encoding="utf8")
    files.extend(old.PREV/f for f in old.EARLIER)
    exe=old.build(tmp,bits,"inspect",list(map(str,files+[driver])))
    result=json.loads(old.run(tmp,exe))
    need(result["blocks"]==sum(result["counts"])==(790311 if bits==32 else 1304749),"coverage")
    need([v["first"] for v in result["paths"]]==[1,*layout()[bits-32]],"seams")
    need(sum(v["active"] for v in result["paths"])==sum(result["ticks"]),"pulse count")
    need(all(v["deepest"]<=REPLAY for v in result["packets"] if v["tag"]!=12),"private limit")
    print("PASS",bits,result["paths"],result["ticks"],flush=True)
    return dict(result,lanes=1)


if __name__=="__main__":
    both(scan)
