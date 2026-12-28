"""Generate synchronous enables on the exact recorded controller. Do not gate an RTL clock."""
from lamp_root import HERE,SHIFT,text,change,sha,pins,need,save,execute,prepare
import ceiling_root,sys,tempfile,re
from pathlib import Path
ROOT=SHIFT/"edge-01"
MODES=("island","frozen_timer","frozen_level","restart","rebound")
def enabled(s):
    # Keep each asynchronous clear at its original priority. No inserted
    # clock expressions. Each synchronous-only block is a contact sampler.
    s=s.replace("input wire clk,","input wire clk,reader_step,")
    s=s.replace("sample(clk,main_ok,","sample(clk,reader_step,main_ok,")
    s=s.replace(".clk(clk),",".clk(clk),.reader_step(reader_step),")
    pattern=r"(always @\(posedge clk or negedge (\w+)\)(?:begin)?\s*if\(!\2\)(?:begin\b.*?\bend\b|[^;]*;)\s*)else\b"
    s,count=re.subn(pattern,r"\1else if(!reader_step)begin end else",s,flags=re.S)
    need(count==s.count("posedge clk or negedge"),("unhandled clock",count,s[:150]))
    return s.replace("always @(posedge clk)begin","always @(posedge clk)if(reader_step)begin")
def shell(src):
    header=src[src.index("module timed_ink"):src.index(");")+2]
    header=change(header,"module timed_ink #(parameter integer W=7,FAULT=0,STYLE=0)(","""module edge_reader #(parameter integer W=7,KIND=0,WIDTH=5)(
    input wire reader_step,ref_ok,output wire [5:0] lamp,output wire [WIDTH-1:0] remaining,
    output wire vote,""")
    return header+"""
    wire run=main_ok && present;
    wire [W-1:0] demand;
    timed_ink #(.W(W)) reader(.program_bit(demand),.*);
    assign program_bit=reader_step?demand:0;
    assign vote=reader_step && confirm;
    // Event 010 is the registered action's data input at the original
    // reader's final decision. No stop or time measurement creates it.
    wire decision=phase==5 && event_out==2;
    wire base=bound && |assigned && sensor_ok && panel_ok && owner_live &&
        enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire healthy_a=base && policy[0] && !deny[0] && !withdraw[0];
    wire healthy_b=base && policy[3] && !deny[1] && !withdraw[3];
    last_edge #(.KIND(KIND),.WIDTH(WIDTH)) outlet(.selected(show),.*);
endmodule
"""
def assemble(d):
    files=ceiling_root.assemble(d)
    body=shell(text(d/"timed_ink_top.sv"))
    result=[]
    for f in files:
        content=text(d/f)
        if f=="port/seat_reader.sv":
            content=re.search(r"module seat_rule\(.*?endmodule",content,re.S)[0]+"\n"
        s=enabled(content)
        n="ce_"+Path(f).name
        (d/n).write_bytes(s.encode());result.append(n)
    (d/"island.sv").write_bytes(body.encode())
    (d/"last_edge.sv").write_bytes((HERE/"last_edge.sv").read_bytes())
    return result+["last_edge.sv","island.sv"]
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","edge_reader","-o","sim",*files))
        print("enable branches",sum(text(d/n).count("if(!reader_step)begin end") for n in files))
