"""The observer already owns a clock. Let it also reject a stale human press."""
from edge_root import HERE,SHIFT,need,change,text,execute,prepare,save,pins,sha,sys,tempfile,Path
from post_run import digest
import edge_root
ROOT=SHIFT/"press-01"
MODES=("local","old","stopped_age","held","forgot_seal","reject_pause","late_view")
REVIEW="ce_timed_step_quiet_review.sv"
TICKET="ce_step_hold_still_ember.sv"
def alter(n,src,mode):
    if mode=="old":return src
    if n==REVIEW:
        patch=text(HERE/"press_review.svh").rstrip()
        if mode=="stopped_age":
            patch=change(patch,"                age<=age+1'b1;\n","")
            patch=change(patch,"button || age==LAST ||","button ||")
        if mode=="held":patch=change(patch,"!intact || button ||","!intact ||")
        if mode=="late_view":
            patch=patch[:patch.index("                if(!sample_ok")]+"""                if(age==LAST)state<=OVER;
            end
        end else if(!bound)begin state<=COLLECT;age<=0;copy<=0;end"""
        if mode=="reject_pause":
            patch="""        else if(!reader_step)begin
            if(reviewing)state<=OVER;
        end else if(!bound)begin state<=COLLECT;age<=0;copy<=0;end"""
        return change(src,"        else if(!reader_step)begin end else if(!bound)begin state<=COLLECT;age<=0;copy<=0;end",patch)
    if n==TICKET and mode!="forgot_seal":
        test="1'b1" if mode=="reject_pause" else "!report_live"
        return change(src,"        else if(!reader_step)begin end else if(arm_offer) owner_ticket<=1;",
            f"""        else if(!reader_step)begin
            if({test})owner_ticket<=0;
        end else if(arm_offer) owner_ticket<=1;""")
    if n=="island.sv":
        return change(src,"reader(.program_bit(demand),.*);",
                      "reader(.sample_ok(sample_ok && ref_ok),.program_bit(demand),.*);")
    return src
def assemble(d,mode="local"):
    need(mode in MODES,mode);files=edge_root.assemble(d);out=[]
    for n in files:
        s=text(d/n);next_=alter(n,s,mode)
        if s!=next_:
            n="panel_"+n;(d/n).write_bytes(next_.encode())
        out.append(n)
    return out
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for mode in MODES:
            d=Path(tmp)/mode;d.mkdir()
            names=assemble(d,mode)
            print(mode,execute(d,"iverilog","-g2012","-Wall","-s","edge_reader","-o","test",*names))
