"""Build a separate permission latch, a shared ticket and their controls.
Extend the recorded sample boundary without modifying prior source files.
"""
from stamp_root import HERE,ROOT as PREV,BASE,EXTRA,generate,setup as dated_setup,change,sha,save,execute,need,pins
from pathlib import Path
import sys,re,tempfile
ROOT=PREV.parent/"offer-01"
NAMES=("dated","shadow","hold","retry")
def variant(d,prefix):
    shadow=prefix=="shadow"
    reopen=prefix=="retry"
    names=[]
    for path in (("review.sv",) if shadow else ("still_ember.sv","interlock.sv","roles_tap.sv","review.sv")):
        s=(d/("dated_"+path)).read_text()
        if path=="review.sv":
            s=change(s,"wire ok_to_review=sample_ok && reviewing && intact && ready && open_slot;",
                     """wire contact_ok=main_ok && bound && owner_live && panel_ok &&
                     |(initial_mask & policy & ~withdraw);
    wire arm_offer=(begin_offer && qualified && !early)"""+
                     (" || state==BLANK || state==PRESENT" if reopen else "")+""";
    wire window_active;
    wire ok_to_review=window_active && sample_ok && reviewing && intact && ready && open_slot;""")
            if reopen:
                s=change(s,"ok_to_review=window_active &&","ok_to_review=(state!=ARM || window_active) &&")
            if shadow:
                s=change(s,"wire window_active;","""wire window_active;
    reg kept;
    assign window_active=kept;
    always @(posedge clk or negedge contact_ok)
        if(!contact_ok)kept<=0;
        else if(arm_offer)kept<=1;
        else if(!reviewing || !intact || !sample_ok)kept<=0;""")
                s=change(s,"module dated_review #","module shadow_review #")
        else:
            n=2 if path=="still_ember.sv" else 1
            s=change(s,"input wire report_live,","input wire arm_offer,contact_ok,output wire window_active,\n    input wire report_live,",n)
            if path=="interlock.sv":
                s=change(s,"protected_side(.report_live(report_live),",
                  "protected_side(.arm_offer(arm_offer),.contact_ok(contact_ok),.window_active(window_active),.report_live(report_live),")
            if path=="still_ember.sv":
                s=change(s,"wire owner_ok=main_ok && owner_live;",
                  """wire owner_ok=main_ok && owner_live && contact_ok;
    assign window_active=owner_ticket;""")
                # The window opens on the offer. Only a confirmed press can
                # still set live_ticket and enter SEAL. These remain separate.
                s=change(s,"else if(accept) owner_ticket<=1;","else if(arm_offer) owner_ticket<=1;")
        if not shadow:s=s.replace("dated_",prefix+"_")
        name=prefix+"_"+path
        (d/name).write_text(s)
        names.append(name)
    return names
def build(d,files):
    for name in NAMES[1:]:
        files.extend(variant(d,name))
    return files
def setup(d,extra=()):return build(d,dated_setup(d,extra))
def emit(d):
    for path in BASE+EXTRA:(d/path.name).write_bytes(path.read_bytes())
    return build(d,generate(d))
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=setup(d)
        for n in NAMES:
            print(n,execute(d,"iverilog","-g2012","-Wall","-s",n+"_review","-o","sim",*files))
