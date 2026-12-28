"""Interpose at VERIFY. Keep the original registered lamp and all independent veto paths."""
from rails_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import rails_root as rails
ROOT=rails.ROOT.parent/"catchup-01"
MODES=("wait","now","cached","plain","unchecked")
def ports(s):
    return change(s,"output wire frame_ok,returned,",
                  "output wire frame_ok,returned,advance,qualified,waiting,kept,fresh,")
def shell(d):
    s=ports(change(rails.shell(d),"module rails_reader","module catchup_reader"))
    s=s.replace(".STYLE(STYLE)",".STYLE(STYLE==3 ? 2:0)")
    return change(s,"    gap_reader #(.MODE(0)) gate(.*);","""    wire [2:0] candidate;
    wire verify=phase==5;
    wire eligible=candidate==2 && ref_ok && |remaining && (show==1 || show==8);
    catchup_guard #(.STYLE(STYLE)) guard(.live(returned),.*);
    // No public release event on the held edge. Underlying electronics
    // still see the live owner contacts, reports, timer and grant bank.
    assign event_out=verify && !advance ? 3'd0:candidate;
    gap_reader #(.MODE(0)) gate(.event_out(candidate),.reader_step(advance),
                               .returned(qualified),.*);""")
def assemble(d):
    fs=rails.prior.gap_root.assemble(d)
    for n in ("rails_link.sv","catchup_guard.sv"):
        (d/n).write_bytes((HERE/n).read_bytes())
    (d/"catchup_reader.sv").write_bytes(shell(d).encode())
    return fs+["rails_link.sv","catchup_guard.sv","catchup_reader.sv"]
