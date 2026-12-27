"""Assemble separate physical descriptions. No runtime build selector."""
from pathlib import Path
import json,sys,tempfile
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"the-short-list"
sys.path.insert(0,str(BASE))
import assemble_list as prior
from assemble_list import old,need,change,read,REPLAY

STYLES=("workshop","tight","four")


def general(s,style):
    need(style in STYLES,style)
    jump=read(HERE/"leap.inc")
    marker="    integer j,step_l,step_h;"
    if style=="workshop":
        # Keep every old sentinel. Only replace the phase successor.
        need(s.count("f<=f+1;")==2,"successor")
        s=change(s,marker,jump+"\n"+marker).replace("f<=f+1;","f<=landing;")
        return change(s,"else begin f<=0;state<=PREP;end","else begin f<=landing;state<=PREP;end")
    jump=change(jump,"TIGHTEN=0","TIGHTEN=1")
    if style=="four":
        jump=change(jump,"PASSES=1","PASSES=4")
    head=s[:s.index(marker)]
    head=head[:head.index("    function automatic integer cost")]+head[head.index("    // l=0"):]
    head=change(head,"SETUP=0,PREP=1,TEST=2,TRAY=3,CRATE=4,BILL=5,DONE=6","SETUP=0,PREP=1,TEST=2,DONE=3")
    head=change(head,"integer w,mask,f,t,base,last;","integer w,mask,f,t;")
    head=change(head,"integer tray_low,crate_high,bottom,top,lo_k,hi_k;","integer bottom,top;")
    head=change(head,"have_high,all_first,advance;","have_high,advance;")
    packet=read(prior.BASE/"family.inc").replace("single_crate","fits_one")
    return head+jump+"\n"+change(read(HERE/"tail.inc"),"        // INSERT_FAMILY",packet)+"\n"


def sources(style,folder,online=True):
    paths=prior.sources(33,folder,online,1)
    path=folder/"skip.sv"
    path.write_text(general(read(path),style),encoding="utf8")
    return paths


def compiled(tmp,style,top,driver):
    tmp.mkdir(exist_ok=True)
    folder=tmp/"source"
    files=sources(style,folder,top=="first_light")
    if top=="inspect":
        files.append(prior.pack.probe(folder))
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    if driver=="check.cpp":
        driver=folder/"verify.cpp"
        driver.write_text(change(read(prior.BASE/"verify.cpp"),"g<=14;","g<=15;"),encoding="utf8")
    else:
        driver=old.PREV/driver
    return old.build(tmp,33,top,list(map(str,files+[driver])))


def suite(test):
    with tempfile.TemporaryDirectory(prefix="sunflower-") as d:
        data=[dict(test(Path(d)/style,style),style=style) for style in STYLES]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass workshop, tight or four and a fresh export folder. Set first_light BITS=33.")
    for f in sources(sys.argv[1],Path(sys.argv[2]).resolve()):
        print(f.name)
