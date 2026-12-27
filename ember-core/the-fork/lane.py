"""One structural address boundary, two private routes and one public deadline."""
import json,sys,tempfile
from pathlib import Path
from divide import prefix
import left,right
HERE=Path(__file__).resolve().parent
COMPACT=HERE.parent/"mirror-harvest"
GENERAL=HERE.parent/"sunflower-step"
sys.path.insert(0,str(COMPACT))
import harvest
sys.path.insert(0,str(GENERAL))
import exact
from harvest import old,short,read,need,change,REPLAY


def mapped(s,bits):
    # Class boundary is evaluated at build time independently of the
    # hardware measurements and every user word. One scalar per build.
    s=change(s,"    wire emit;",f"""    localparam [32:0] CUT=33'd{prefix(bits)["split"]};
    wire emit,private_done;
    wire [3:0] private_section;""")
    s=change(s,"    walk #", """    wire choose_upper=33'(key)>=CUT;
    // Keep fine-grained section and branch inside. Only global progress
    // is reported to the supervisor. Private pins are for bench use.
    assign section={1'b0,stage};
    walk #""")
    s=change(s,".finished(finished),.phase(phase),.section(section)",
             ".upper(choose_upper),.drained(private_done),.finished(finished),.phase(phase),.section(private_section)")
    return change(s,".key(key),.emit(emit)",".key(key),.upper(choose_upper),.cut(CUT),.drained(private_done),.emit(emit)")


def select(s):
    s=change(s,"    input wire emit,finished,input wake_block_t item,","""    input wire upper,drained,input wire [32:0] cut,
    input wire emit,finished,input wake_block_t item,""")
    s=change(s,"reg [32:0] original,cursor,quot;","reg [32:0] original,cursor,quot,expected_end;")
    s=change(s,"cursor<=1;quot<=0;","cursor<=1;expected_end<=0;quot<=0;")
    s=change(s,"                  original<=source;","""                  cursor<=upper?cut:33'd1;
                  expected_end<=upper?(BITS==32?33'd4201456088:33'd7433170328):cut;
                  original<=source;""")
    return change(s,"if(!found || cursor!=(BITS==32 ? 33'd4201456088 : 33'd7433170328))",
                  "if(!found || !drained || cursor!=expected_end)")


def sources(bits,folder,online=True):
    need(bits in (32,33),"select a supported width")
    if bits==32:
        paths=harvest.sources(folder,online)
    else:
        paths=exact.sources("exact",folder,online)
    def edit(name,proc):
        p=folder/name
        p.write_text(proc(read(p)),encoding="utf8")
    def scanner(text):
        head=text[:text.index("module walk #")]
        if bits==32:
            head=left.front(head,change)
        return head+read(HERE/"budget.sv")+"\n"
    edit("prefix.sv",scanner)
    if bits==32:
        edit("phase.sv",lambda s:left.compact_decode(s,change))
        edit("windows.sv",lambda s:left.windows(s,change))
        edit("skip.sv",lambda s:left.crates(s,change))
    else:
        edit("windows.sv",lambda s:right.windows(s,change))
        edit("phase.sv",lambda s:right.general_decode(s,change,read(COMPACT/"shape.inc")))
        # All narrow ordinals are now local to the restored row.
        edit("bundle.sv",lambda s:change(s,"if(src.kind==6 || src.kind==7)begin","if(src.kind==6)begin"))
    if online:
        edit("top.sv",lambda s:mapped(s,bits))
        edit("resolve.sv",select)
    return paths


def build(tmp,bits,top,driver):
    tmp.mkdir(exist_ok=True)
    src=tmp/"source"
    paths=sources(bits,src,top!="inspect")
    if top=="inspect":
        paths.append(probe(src))
    if driver!="interruption.cpp":
        paths.extend(old.PREV/f for f in old.EARLIER)
    if driver=="check.cpp":
        original=change(read(short.BASE/"verify.cpp"),"g<=14;","g<=15;")
        code=original[:original.index("int main(){")]
        code=change(code,"Vinspect d;", "Vinspect d;\n"+read(HERE/"state.inc"))
        code=change(code,"    section[d.section]++;", """    if(d.drained){pad[side]++;step();return;}
    section[d.section]++;""")
        code=change(code,"    while(!d.finished){","""    while(true){
        if(d.finished){
            check(d.drained && weight==0,"deadline or weight");
            scans[side]=tick;
            if(side==1)return;
            check(cursor==d.first_high,"independent split");
            splice_point=cursor;side=1;launch();
            continue;
        }""")
        code=change(code,"    next();\n    check(!d.finished,","    next();\n    check((s.kind>=Wide)==bool(side),\"route\");\n    check(!d.finished,")
        code=change(code,"    ++counts[s.kind];","""    if(side==0)last_low=cursor+U(n)*stride-1;
    if(side==1 && legal && !first_valid_high)first_valid_high=cursor;
    if(side==1 && !legal && !first_hole)first_hole=cursor;
    ++counts[s.kind];""")
        code+=read(HERE/"join.inc")+"\n"+original[original.index("    auto print="):]
        driver=src/"both.cpp"
        driver.write_text(code,encoding="utf8")
    else:
        driver=old.PREV/driver
    return old.build(tmp,bits,top,list(map(str,paths+[driver])))


def probe(src):
    f=short.pack.probe(src)
    s=read(f)
    s=change(s,"    input wire clk,reset_n,start,","""    input wire clk,reset_n,start,upper,
    output wire drained,output wire [32:0] first_high,""")
    s=change(s,"    wake_block_t source,",f"""    assign first_high=BITS==32 ? 33'd{prefix(32)["split"]}:33'd{prefix(33)["split"]};
    wake_block_t source,""")
    s=change(s,".emit(emit),.item(raw_group)",".emit(emit),.item(raw_group),.upper(upper),.drained(drained)")
    s=change(s,"33'(member)*33'(source.slots)","(group_prefix?33'd0:33'(member))*33'(source.slots)")
    f.write_text(s,encoding="utf8")
    return f


def both(fn):
    with tempfile.TemporaryDirectory(prefix="fork-boot-") as wd:
        runs=[fn(Path(wd)/str(bits),bits) for bits in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(runs,out,indent=1)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh folder. Use the same BITS on first_light.")
    for p in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(p.name)
