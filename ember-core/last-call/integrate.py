"""Build a read-only first-answer experiment on each original two-edge PECAN reader."""
from pathlib import Path
import sys,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"both-ends"))
import ends

def edit(s,old,new):
    if s.count(old)!=1:raise ValueError("source has changed: "+old)
    return s.replace(old,new)

def emit(bits,dest,protected=True):
    files=ends.sources(bits,dest,2)
    if not protected:return files
    reply=ends.schedule(bits,2)["reply"]
    if reply!={32:865,33:852}[bits]:raise ValueError("schedule changed")
    t=dest/"top.sv"
    s=t.read_text(encoding="utf8")
    s=edit(s,"    input wire clk,reset_n,bound,", """    input wire fresh_issue, owner_live, history_ok,
    // Grant revision, attachment, audience and history. Set before publication.
    input wire [3:0] changes,
    input wire clk,reset_n,bound,""")
    s=edit(s,"    arithmetic_reader #",f"""    // One bounded read. A veto cannot mint an answer or change its data.
    wire clear_to_sample;
    wire current_veto = !owner_live || !history_ok || (|changes) ||
        stop || !bound || saved==0 || (started && saved!=entry_word);
    last_call #(.LAST({reply})) fence(
        .clk(clk),.reset_n(reset_n),.issue(fresh_issue),.current_veto(current_veto),
        .rights({{allow_capacity,permit}}),.clear_to_sample(clear_to_sample));
    arithmetic_reader #""")
    s=edit(s,".stop(stop),.request(request),",
           ".stop(stop),.clear_to_sample(clear_to_sample),.request(request && code<7),")
    # Suppress legacy and mutation paths in this read-only fixture.
    s=edit(s,".allow_move(allow_move)",".allow_move(1'b0)")
    s=edit(s,".source_bound(source_bound)",".source_bound(1'b0)")
    t.write_text(s,encoding="utf8")
    g=dest/"gate.sv"
    s=g.read_text(encoding="utf8")
    s=edit(s,"    input wire clk,reset_n,bound,", "    input wire clear_to_sample,\n    input wire clk,reset_n,bound,")
    s=edit(s,"strobe<=1;refused<=!reading||!share;","strobe<=clear_to_sample;refused<=!reading||!share;")
    g.write_text(s,encoding="utf8")
    shutil.copyfile(HERE/"last_call.sv",dest/"last_call.sv")
    return [*files,dest/"last_call.sv"]
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("integrate.py 32|33 fresh-directory")
    emit(int(sys.argv[1]),Path(sys.argv[2]))
