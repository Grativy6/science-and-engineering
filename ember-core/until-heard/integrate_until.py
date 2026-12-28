"""Join the notice circuit to the same two complete Last Call readers."""
from pathlib import Path
import sys,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"last-call"))
from integrate import emit as previous, edit, ends

def emit(bits,dest):
    paths=previous(bits,dest,True)
    # Expose the existing saturating terminal count locally. No new deadline.
    f=dest/"last_call.sv";s=f.read_text()
    s=edit(s,"output wire clear_to_sample","output wire clear_to_sample,expired")
    s=edit(s,"    wire first=","    assign expired=age==LIMIT;\n    wire first=")
    f.write_text(s)
    f=dest/"top.sv";s=f.read_text()
    s=edit(s,"input wire fresh_issue, owner_live, history_ok,", """input wire owner_live, history_ok,
    input wire sender_up,pecan_up,grant,withdraw,
    input wire [7:0] w,a,
    output wire ready,reader_reset_n,issue,veto,pending,acknowledged,
    output wire [2:0] command,""")
    s=edit(s,"input wire clk,reset_n,bound,stop,request,confirm,","input wire clk,bound,stop,request,confirm,")
    s=edit(s,"    wake_block_t item;", """    wire reset_n=reader_reset_n;
    wire expired;
    wire quiet=!visible && !held && word==0 && !write_enable && !old_enabled;
    pecan_mailbox custody(.clk(clk),.sender_up(sender_up),.pecan_up(pecan_up),
        .grant(grant),.withdraw(withdraw),.w(w),.a(a),.quiet(quiet),.finished(expired),
        .ready(ready),.reader_reset_n(reader_reset_n),.issue(issue),.veto(veto),
        .pending(pending),.acknowledged(acknowledged),.command(command));
    wake_block_t item;""")
    s=edit(s,"wire current_veto = !owner_live","wire current_veto = veto || !owner_live")
    s=edit(s,".issue(fresh_issue)",".issue(issue),.expired(expired)")
    f.write_text(s)
    shutil.copyfile(HERE/"mailbox.sv",dest/"mailbox.sv")
    return paths+[dest/"mailbox.sv"]
if __name__=="__main__":emit(int(sys.argv[1]),Path(sys.argv[2]))
