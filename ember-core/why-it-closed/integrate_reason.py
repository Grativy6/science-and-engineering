"""Generate the two original readers and insert a private cause recorder in scratch."""
from pathlib import Path
import sys,shutil
HOME=Path(__file__).resolve().parent
PREV=HOME.parent/"until-heard"
sys.path.insert(0,str(PREV))
from integrate_until import edit,emit as previous,ends

def slot(d):
    # One observation tap inside Until Heard. All state transitions stay intact.
    base=(PREV/"mailbox.sv").read_text()
    base=edit(base,"    output wire [2:0] command","    output wire cancel_event,\n    output wire [2:0] command")
    base=edit(base,"    // Durable four-phase return.", """    assign cancel_event=(state==PREP || state==FIRST || state==RUN) &&
                           (!ticket || withdraw) && !finished;
    // Durable four-phase return.""")
    (d/"mailbox.sv").write_text(base)
    for f in ("receipt.sv","slot.sv"):shutil.copyfile(HOME/f,d/f)
    return [d/f for f in ("mailbox.sv","receipt.sv","slot.sv")]

def emit(bits,d):
    files=previous(bits,d)
    extras=slot(d)
    t=d/"top.sv";s=t.read_text()
    s=edit(s,"    input wire sender_up,pecan_up,grant,withdraw,", """    input wire sender_up,pecan_up,grant,withdraw,take,
    output wire present,malformed,output wire [7:0] target,output wire [3:0] reason,""")
    s=edit(s,"    pecan_mailbox custody(","    wire launched;\n    reason_slot custody(.take(take),.launched(launched),.present(present),.malformed(malformed),.reason(reason),.target(target),")
    s=edit(s,".clear_to_sample(clear_to_sample),.request(",".launched(launched),.clear_to_sample(clear_to_sample),.request(")
    t.write_text(s)
    f=d/"gate.sv";s=f.read_text()
    s=edit(s,"    input wire clear_to_sample,","    output reg launched,\n    input wire clear_to_sample,")
    # Observe the very same SCAN decision. The ordinary stop input can
    # asynchronously suppress the public strobe after that sampling edge.
    s=edit(s,"    assign visible=awake && strobe;", """    always @(posedge clk or negedge reset_n) begin
        if(!reset_n) launched<=0;
        else if(awake && phase==SCAN && permitted && index==6 && reading &&
                share && clear_to_sample) launched<=1;
    end
    assign visible=awake && strobe;""")
    f.write_text(s)
    return files+extras[1:]
if __name__=="__main__":
    emit(int(sys.argv[1]),Path(sys.argv[2]))
