"""Integrate the isolated question port with a separate owner condition."""
from pathlib import Path
from writer_results import emit_rtl,text
from writer_root import HERE,ROOT as PREV,need,save,sha,change,execute,pins
import tempfile,sys,shutil
ROOT=PREV.parent/"post-01"
CONFIG={"shared":(0,0),"reference":(1,0),"sampled":(2,0),"event":(0,1),"borrow":(0,2),
        "scope":(0,3),"held":(0,4),"catchup":(0,5),"actor":(0,6),"key":(0,7),"reported":(0,8)}
def assemble(d):
    port=d/"port";emit_rtl(port)
    code=text(port/"quiet_port.sv")
    code=change(code,"module writer_port #(parameter integer CONTROL=0)(","""module post_writer #(parameter integer STYLE=0,MODE=0)(
    input wire arm_key,notice,input wire [1:0] source,target,report,deny,
    input wire reported_notice,output wire [1:0] ticket,output wire [2:0] situation,""")
    code=change(code,"    localparam [2:0] REST=", "    localparam integer CONTROL=0;\n    localparam [2:0] REST=")
    code=change(code,"wire yes_a=online && policy[1] && !withdraw[1];","""wire [5:0] effective_stop=withdraw | {1'b0,deny[1],2'b0,deny[0],1'b0};
    wire yes_a=online && policy[1] && !effective_stop[1];""")
    code=change(code,"wire yes_b=online && policy[4] && !withdraw[4];","wire yes_b=online && policy[4] && !effective_stop[4];")
    code=change(code,"assign submit_cue=state==RUN && match_card && before_ok;","""// A denied writer can still complete the exact frame in private.
    // The invitation is inspected before any owner-facing review.
    wire connected=online;
    wire [1:0] permits={yes_b,yes_a};
    wire window=(state==REST || state==KEY) && inactive && panel_idle && writer_idle;
    wire busy=state>=RUN && state<=REVIEW;
    post_permission #(.STYLE(STYLE),.MODE(MODE)) timing(.*);
    wire eligible=live && (|ticket) && (ticket==leased || MODE==3);
    assign submit_cue=state==RUN && match_card && before_ok && eligible;""")
    code=change(code,"wire card_health=sample_ok && (offer || check_ok);","wire card_health=sample_ok && eligible && (offer || check_ok);")
    code=change(code,"quiet_job gate(.command(command),","quiet_job gate(.withdraw(effective_stop),.command(command),")
    (d/"post_writer.sv").write_bytes(code.encode())
    (d/"post.sv").write_bytes((HERE/"post.sv").read_bytes())
    return sorted("port/"+p.name for p in port.glob("*.sv"))+["post.sv","post_writer.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","post_writer","-o","sim",*files))
