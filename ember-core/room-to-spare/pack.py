"""Stage one reader using the prior sources and three public grouping rules."""
from pathlib import Path
import sys, json, tempfile
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"the-last-crate"
sys.path.insert(0,str(PRIOR))
import reader
old=reader.compose.old
need,change=old.need,old.patch
REPLAY=7424


def read(file):
    return file.read_text(encoding="utf8")


def sources(bits, folder, online=True, lanes=1):
    files=reader.sources(bits,folder,online,lanes)
    def write(name,s):
        (folder/name).write_text(s,encoding="utf8")
    # All edits here are scoped to the new staging folder.
    s=read(folder/"prefix.sv")
    write("prefix.sv",change(read(HERE/"head.sv"),"7424",str(REPLAY))+"\n"+s[s.index("module walk #"):])
    # Keep the established scalar leaf, replace only the private wrapper.
    s=read(folder/"phase.sv")
    write("phase.sv",s[:s.index("// Private arithmetic decoder")]+read(HERE/"recover.sv"))
    if bits==32:
        s=read(folder/"windows.sv")
        s=change(s,"    integer lane;","""    integer lane,pack_k;
    wire pack_wide=SLIM && !narrow && state==OUTPUT_ROW && t-1>=x && t>=y;""")
        s=change(s,"        item='0;","        pack_k=0;item='0;")
        s=change(s,"item.slots=total[10:0];item.rows=rows;",
                 "item.slots=total[10:0];item.rows=rows;\n"+read(HERE/"wide.inc"))
        s=change(s,"(narrow || t==stop_t)","(narrow || t==stop_t || pack_wide)")
        write("windows.sv",s)
    else:
        s=read(folder/"skip.sv")
        s=change(s,"    integer j,step_l,step_h;","""    integer j,step_l,step_h;
    integer kc,exclude,ways_here,slots_here,group_slots;
    reg ban_l,ban_h;""")
        s=change(s,"        emit=emit&&run;","""        emit=emit&&run;
        kc=0;exclude=0;ways_here=0;slots_here=0;group_slots=0;ban_l=0;ban_h=0;
"""+read(HERE/"family.inc"))
        s=change(s,"else if(!phase_ok)f<=f+1;","else if(!phase_ok || single_crate)f<=f+1;")
        # Single-crate families now finish in PREP.
        i=s.index("          TEST:if(single_crate)")
        s=s[:i]+s[s.index("          TRAY:advance",i):]
        write("skip.sv",s)
    if online:
        s=read(folder/"resolve.sv")
        s=change(s,"reg [8:0] phase_index;","reg [12:0] phase_index;")
        s=change(s,"phase_expand #","recover #")
        s=change(s,"phase_index==419","phase_index=="+str(REPLAY-1))
        s=change(s,"same 420 edges","same "+str(REPLAY)+" edges")
        write("resolve.sv",s)
    return files


def probe(tmp):
    doc=read(old.HERE/"inspect.sv")
    doc=change(doc,"phase_expand #","recover #")
    doc=change(doc,".index(member[8:0])",".index(member)")
    doc=change(doc,"    assign repeats=group_prefix?{4'd0,raw_group.span}:ordinary;","""    wire [12:0] group_length;
    folded_count extent_of(.packet(raw_group),.length(group_length));
    assign repeats=group_prefix?group_length:ordinary;""")
    doc=change(doc,"output wire group_prefix","output wire [3:0] group_tag,output wire group_prefix")
    doc=change(doc,"    assign group_prefix=","    assign group_tag=raw_group.kind;\n    assign group_prefix=")
    p=tmp/"inspect.sv"
    p.write_text(doc,encoding="utf8")
    return p


def compiled(tmp,bits,lanes,top,driver):
    tmp.mkdir(exist_ok=True)
    folder=tmp/"source"
    files=sources(bits,folder,top=="first_light",lanes)
    if top=="inspect":
        files.append(probe(folder))
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    files.append(HERE/"verify.cpp" if driver=="check.cpp" else old.PREV/driver)
    return old.build(tmp,bits,top,list(map(str,files)))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh export folder. Set first_light BITS to the same format.")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(f.name)
