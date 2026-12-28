"""Expand all sixteen paths in order with the previous independent driver."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
QT=ROOT.parent/"quarter-turn"
sys.path.insert(0,str(QT))
from original import *
from guide import sources


def scan(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src,False)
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
    s=change(s,"output wire drained,split_edge,","output wire [6:0] triples,output wire drained,split_edge,")
    s=change(s,"endmodule","    assign triples=raw_group.rows[46:40];\nendmodule")
    probe.write_text(s,encoding="utf8")
    files.append(probe)
    orig=change(read(lane.short.BASE/"verify.cpp"),"g<=14;","g<=15;")
    code=orig[:orig.index("int main(){")]
    code=change(code,"Vinspect d;", """Vinspect d;
#include <fstream>
std::ofstream records("members",std::ios::binary);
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
    int lo_w=0,hi_w=0,height=0,top_y=0;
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
        lo_w=a;hi_w=b;height=h;top_y=T;
        delay=s.y+1;
        while(a<b){
            int mid=h>60?a:(a+b)/2;
            delay+=h>60?12:std::min(T,mid+s.x-1)-a+1;
            if(s.w<=mid)b=mid;
            else a=mid+1;
        }
    }
    // One row per occupied interval in the original order.
    // All submembers, holes included, use the group's exact address total.
    unsigned int row[]={side*3+piece, unsigned(s.kind),unsigned(d.group_prefix?d.group_tag:0),
        unsigned(d.group_prefix?d.member:0),unsigned(d.group_prefix?d.repeats:1),
        unsigned(d.group_prefix?weight:0),unsigned(d.group_prefix?d.extent:U(n)*stride),
        unsigned(U(n)*stride),unsigned(delay),unsigned(s.w),unsigned(s.x),unsigned(s.y),unsigned(s.p),unsigned(lo_w),unsigned(hi_w),unsigned(height),unsigned(top_y),unsigned(d.triples)};
    records.write(reinterpret_cast<char*>(row),sizeof(row));
    auto& peak=peaks[side][piece];
    if(delay>peak){peak=delay;keys[side][piece]=cursor;types[side][piece]=s.kind;}
    ++counts[s.kind];""")
    code+=read(HERE/"sections.inc")+"\n"+orig[orig.index("    auto print="):]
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
    return score(result,tmp/"members")


def score(result,file):
    import struct,hashlib
    loc=1;bits=result["bits"]
    paths=result["paths"]
    original=[x for p in paths for x in p["peaks"]]
    measured=[0]*48
    scanned=[x for p in paths for x in p["runs"]]
    all_fw=all_new=backwards=splits=0
    # Keep one strongest witness per section and direction.
    record=[[None,None] for j in range(48)]
    def push(j,rev,cost,key,offset):
        old=record[j][rev]
        if old is None or old[0]<cost:
            record[j][rev]=[cost,key,kind,offset,tag,int(rev),ix,L,w,delay]
    with file.open("rb") as data:
        for _ in range(result["blocks"]):
            j,kind,tag,ix,L,off,total,size,delay,w,x,y,p,a,b,h,limit,triple=struct.unpack("<18I",data.read(72))
            need(size>0 and off+size<=total,"interval")
            measured[j]=max(measured[j],delay)
            all_fw+=size*delay
            fw=delay
            back=L-ix
            both=(bits==32 and tag==10) or (bits==33 and tag==15)
            if tag==14:
                m=0;l=1
                for k in range(5,-1,-1):
                    digit=(ix//(3**(5-k)))%3
                    if triple&(1<<k):
                        m+=l*digit;l*=3
                    else:need(not digit,"zero digit")
                fw,back=m+1,l-m
                both=True
            if tag==12:
                need(ix==(w-a)*h+y,"spare index")
                both=h>60
                if both:
                    back=12*min(b-w+1,b-a)+min(h,limit-w+1)-y
                else:
                    fw=y+1
                    while b-a>=8:
                        mid=(a+b)//2
                        fw+=min(limit,mid+x-1)-a+1
                        if w<=mid:b=mid
                        else:a=mid+1
                    fw+=12*min(w-a+1,b-a)
            fwd=max(0,min(size,(total+1)//2-off)) if both else size
            if fwd:push(j,False,fw,loc,0)
            if fwd<size:push(j,True,back,loc+fwd,fwd)
            splits+=int(0<fwd<size)
            backwards+=size-fwd
            all_new+=fwd*fw+(size-fwd)*back
            loc+=size
        need(data.read(1)==b"" and loc==result["positions"]+1,"coverage")
    need(original==measured,"unchanged costs")
    for j,dirs in enumerate(record):
        winner=max([v for v in dirs if v is not None])
        path=paths[j//3];u=j%3
        for k,val in zip(("peaks","keys","types","offsets"),winner[:4]):
            path.setdefault(k,[0,0,0])[u]=val
        path["joint"][u]=winner[0]+scanned[j]
    old=result["maximum"]
    result["maximum"]=max(max(p["joint"]) for p in paths)
    print("NEW",bits,result["maximum"],[max(p["joint"]) for p in paths],backwards,splits,flush=True)
    return dict(result,lanes=1,prior=old,interval_hash=hashlib.sha256(file.read_bytes()).hexdigest(),
                ends=record,reversed=backwards,splits=splits,old_depth_sum=all_fw,new_depth_sum=all_new)

if __name__=="__main__":
    plan,full=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(2)]
    both(scan)
