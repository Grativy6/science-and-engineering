"""Expand all sixteen paths in order with the previous independent driver."""
from quarter import *


def scan(tmp,bits,rate):
    tmp.mkdir()
    src=tmp/"source"
    files=[v for v in sources(bits,src,rate) if v.name!="top.sv"]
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
    if rate==4:
        s=change(s,"    input wire clk,reset_n,start,","    input wire clk,quad,reset_n,start,")
        s=change(s,".route(route),",".route(route),.quad(quad),")
    probe.write_text(s,encoding="utf8")
    files.append(probe)
    orig=change(read(lane.short.BASE/"verify.cpp"),"g<=14;","g<=15;")
    code=orig[:orig.index("int main(){")]
    code=change(code,"Vinspect d;", """Vinspect d;
int peaks[16][3]{},types[16][3]{};U keys[16][3]{};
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
    int delay=d.group_prefix?d.member+1:1;
    if(s.kind==Spare){
        int a=1,b=0,T=254+s.p-(s.x==maximal(s.p)?0:s.x),h=0;
        while(s.w>b){
            a=b+1;
            h=std::min(s.x,T-a+1);
            b=std::min({255,T,a+7424/h-1});
            if(h>60)b=std::min(b,a+(729-h)/12);
            if(slim&&s.p==1&&s.x%7==0&&s.x!=420&&a<=6)b=std::min(6,b);
        }
        delay=s.y+1;
        while(a<b){
            int mid=h>60?a:(a+b)/2;
            delay+=h>60?12:std::min(T,mid+s.x-1)-a+1;
            if(s.w<=mid)b=mid;
            else a=mid+1;
        }
    }
    auto& peak=peaks[side][piece];
    if(delay>peak){peak=delay;keys[side][piece]=cursor;types[side][piece]=s.kind;}
    ++counts[s.kind];""")
    code+=read(HERE/"sections.inc")+"\n"+orig[orig.index("    auto print="):]
    one="d.clk=!d.clk;d.eval();" if rate==2 else """if(!d.clk && !d.quad)d.clk=1;
    else if(d.clk && !d.quad)d.quad=1;
    else if(d.clk && d.quad)d.clk=0;
    else d.quad=0;
    d.eval();"""
    code=change(code,"d.clk=1;d.eval();d.clk=0;d.eval();",one)
    code=change(code,"d.eval();step();tick=0;",("d.quad=0;" if rate==4 else "")+
                "d.eval();"+"step();"*rate+"tick=0;")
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
    for v in result["paths"]:
        v["joint"]=[n+p for n,p in zip(v["runs"],v["peaks"],strict=True)]
    result["maximum"]=max(max(v["joint"]) for v in result["paths"])
    print("PASS",bits,result["maximum"],[max(v["joint"]) for v in result["paths"]],flush=True)
    for path,ref in zip(result["paths"],ref_profile[bits-32]["paths"],strict=True):
        need(all(path[k]==ref[k] for k in ("first","last","runs","joint","peaks","keys","types")),"schedule")
    need(result["maximum"]==PEAK[bits] and result["walk_done"]==PEAK[bits]+4,"deadline")
    return dict(result,lanes=1,rate=rate)


if __name__=="__main__":
    from original import Path,sys
    plan,full,ref_profile=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(3)]
    run_all(scan)
