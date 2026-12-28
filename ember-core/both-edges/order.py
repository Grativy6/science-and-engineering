"""Expand all sixteen paths in order with the previous independent driver."""
from edges import *
from guide import both


def scan(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=[f for f in sources(bits,src,True) if f.name!="top.sv"]
    header=src/"prefix.sv"
    s=change(read(header),"    input wire [3:0] route,","    output wire split_edge,shortcut,input wire [3:0] route,")
    s=change(s,"    wire load=advance","    assign split_edge=advance;assign shortcut=skip_now;\n    wire load=advance")
    header.write_text(s,encoding="utf8")
    probe=lane.short.pack.probe(src)
    s=change(read(probe),"    input wire clk,reset_n,start,","""    input wire clk,reset_n,start,
    input wire [3:0] route,input wire [32:0] extent_in,offset,output wire drained,split_edge,shortcut,""")
    s=change(s,".emit(emit),.item(raw_group)", """.route(route),.offset(offset),.extent(extent_in),.drained(drained),.split_edge(split_edge),.shortcut(shortcut),
        .seek(1'b0),.window('0),.seek_last(),.seek_value(),.emit(emit),.item(raw_group)""")
    s=change(s,"33'(member)*33'(source.slots)","(group_prefix?33'd0:33'(member))*33'(source.slots)")
    probe.write_text(s,encoding="utf8")
    files.append(probe)
    orig=change(read(lane.short.BASE/"verify.cpp"),"g<=14;","g<=15;")
    code=orig[:orig.index("int main(){")]
    code=change(code,"Vinspect d;", """Vinspect d;
unsigned side=0,piece=0,fences=0,skips=0;
U at[16][4]{},scans[16][3]{},rest[16][3]{},initial[16]{1},end_id[16]{},valid_start[16]{};
void launch();""")
    code=change(code,"    section[d.section]++;", """    if(d.drained){rest[side][piece]++;step();return;}
    section[d.section]++;""")
    code=change(code,"    while(!d.finished){","""    while(true){
        if(d.finished){
            check(d.drained && weight==0,"drain");
            check(fences==3 && skips==2,"skip count");
            scans[side][piece]=tick;
            if(++piece==3){
                end_id[side]=cursor-1;
                if(side==15){piece=2;return;}
                ++side;piece=0;initial[side]=cursor;
            }
            launch();continue;
        }
        if(d.split_edge){
            check(fences<3 && d.shortcut==(piece!=fences),"segment order");
            if(d.shortcut){
                check(d.emit && d.extent==at[side][fences+1]-at[side][fences],"skipped extent");
                skips++;
            }else check(!d.emit && cursor-initial[side]==at[side][piece+1],"sum at mark");
            ++fences;step();continue;
        }""")
    code=change(code,"    ++counts[s.kind];","""    // Compare the independent enumeration with the scheduled cut addresses.
    check(side<16,"route order");
    if(legal&&!valid_start[side])valid_start[side]=cursor;
    ++counts[s.kind];""")
    code+=read(BASE/"join.inc")+"\n"+orig[orig.index("    auto print="):]
    # The probe controls members between edges. Step exactly one physical
    # edge per work sample. Start each test on a rising edge after reset.
    code=change(code,"d.clk=1;d.eval();d.clk=0;d.eval();","d.clk=!d.clk;d.eval();")
    code=change(code,"d.eval();step();tick=0;","d.eval();step();step();tick=0;")
    driver=src/"check.cpp"
    driver.write_text(code,encoding="utf8")
    files.extend(old.PREV/f for f in old.EARLIER)
    exe=old.build(tmp,bits,"inspect",list(map(str,files+[driver])))
    limits=plan[bits-32]["options"][1]["limits"]
    arg=" ".join(str(row[2]) for span in limits for row in span)+"\n"
    result=json.loads(old.run(tmp,exe,data=arg))
    previous=full[bits-32]
    for key in ("positions","blocks","counts","owner_checks","holes","physical","packets","ticks"):
        need(result[key]==previous[key],key)
    for v,u,cuts in zip(result["paths"],previous["paths"],limits,strict=True):
        need(all(v[k]==u[k] for k in ("first","last","live")),"move")
        end=[0]+[j[0] for j in cuts]
        need(v["runs"]==[y-x for x,y in zip(end,end[1:])],"exact edge count")
    need(result["blocks"]==sum(result["counts"])==(790311 if bits==32 else 1304749),"coverage")
    need([v["first"] for v in result["paths"]]==[1,*layout()[bits-32]],"seams")
    need(sum(sum(v["runs"]) for v in result["paths"])==sum(result["ticks"]),"pulse count")
    need(all(v["deepest"]<=REPLAY[bits] for v in result["packets"] if v["tag"]!=12),"private limit")
    print('PASS both edges',bits,result['blocks'],result['owner_checks'],flush=True)
    return dict(result,lanes=1)


if __name__=="__main__":
    from guide import Path,sys
    plan,full=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(2)]
    both(scan)
