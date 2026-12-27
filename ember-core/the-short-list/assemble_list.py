"""Build the compact reader by extending a fresh Room to Spare export."""
from pathlib import Path
import json,sys,tempfile
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"room-to-spare"
sys.path.insert(0,str(BASE))
import pack
from pack import need, change, reader, PRIOR, old, REPLAY, read


def narrow(s):
    s=change(s,"    integer lane,pack_k;",read(HERE/"narrow.inc")+"\n    integer lane,pack_k;")
    s=change(s,"            if(pack_wide)begin","""            if(narrow)begin
                item=rectangle;
                emit=run && state==FAMILY && eligible && x0<=x1 && y0<=y1 && weight_rows>0;
            end
            if(pack_wide)begin""")
    s=change(s,"(!SLIM || !eligible || x1<x0 || y1<y0)","(narrow || !SLIM || !eligible || x1<x0 || y1<y0)")
    # All remaining OUTPUT_ROW work is wide. Narrow never enters that state.
    s=change(s,"(narrow || t==stop_t || pack_wide)","(t==stop_t || pack_wide)")
    s=s.replace("state<=narrow?OUTPUT_ROW:RANGE;","state<=RANGE;")
    return s


def crates(s):
    marker="    // Bounds for this single crate count."
    declarations="""    integer kc,exclude,ways_here,slots_here,group_slots;
    reg ban_l,ban_h;
"""
    s=change(s,marker,read(HERE/"jump.inc")+"\n"+declarations+marker)
    group=change(read(BASE/"family.inc"),"General format only.","Subtract the compact tray agreements.")
    group=change(group,"            item='0;", """            group_slots=group_slots-removed*count;
            item='0;""")
    marker="    end\n    assign finished=state==DONE;"
    s=change(s,marker,"""        kc=0;exclude=0;ways_here=0;slots_here=0;group_slots=0;ban_l=0;ban_h=0;
"""+group+"\n"+marker)
    s=change(s,"else if(count<2)mask<=mask+2;","else if(count<2 || omit_mask)mask<=mask+2;")
    step="""if(f+phase_step>=limit)begin mask<=mask+2;f<=0;state<=SETUP;end
                else begin f<=f+phase_step;state<=PREP;end"""
    s=change(s,"if(pivot==0)begin f<=f+1;state<=PREP;end","if(pivot==0)begin\n                "+step+"\n            end")
    s=change(s,"""              if(f>=limit)begin mask<=mask+2;state<=SETUP;end
              else if(!phase_ok)f<=f+1;""","""              if(!phase_ok || single_crate)begin
                """+step+"\n              end")
    return s


def decode(s):
    # The old decoder restores a single general one-crate member. Re-check
    # both compact tray conditions on just that member during private replay.
    s=change(s,"    reg hit_zero,hit_high,proper;","""    reg hit_zero,hit_high,proper,first_tray;
    integer tray_lo,tray_hi;""")
    s=change(s,"        result=phase_item;","""        result=phase_item;
        first_tray=1;tray_lo=1;tray_hi=255;""")
    marker="        end else if(packet.kind==14)begin"
    s=change(s,marker,read(HERE/"unpack.inc")+"\n"+marker)
    s=change(s,"                    if(low==0)hit_zero=1;","""                    if(high>=j+1)first_tray=0;
                    if(j+2-low>tray_lo)tray_lo=j+2-low;
                    if(2*(j+1)-high<tray_hi)tray_hi=2*(j+1)-high;
                    if(low==0)hit_zero=1;""")
    s=change(s,"proper && hit_zero && hit_high;","proper && hit_zero && hit_high && !first_tray && tray_lo>tray_hi;")
    return s


def sources(bits,folder,online=True,lanes=1):
    files=pack.sources(bits,folder,online,lanes)
    if bits==32:
        for name,fn in (("windows.sv",narrow),("skip.sv",crates),("phase.sv",decode)):
            path=folder/name
            path.write_text(fn(read(path)),encoding="utf8")
    return files


def compiled(tmp,bits,lanes,top,driver):
    tmp.mkdir(exist_ok=True)
    folder=tmp/"source"
    files=sources(bits,folder,top=="first_light",lanes)
    if top=="inspect":
        files.append(pack.probe(folder))
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    if driver=="check.cpp":
        driver=folder/"verify.cpp"
        driver.write_text(change(read(BASE/"verify.cpp"),"g<=14;","g<=15;"),encoding="utf8")
    else:
        driver=old.PREV/driver
    return old.build(tmp,bits,top,list(map(str,files+[driver])))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh export folder. Set first_light BITS to match.")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(f.name)
