"""Unbounded island check, clock-enable equivalence and failing control witnesses."""
from edge_root import *
import re
from seven_prove import model as initial
def model():
    b=initial()
    b=b[:b.index("// This is an isolated owner read")]
    b=b[b.index("module ink_proof #"):]
    b=change(b,"module ink_proof #(parameter integer W=7","module edge_proof #(parameter integer KIND=0,W=7")
    b=change(b,"input wire clk,power,","input wire clk,enable,ref_ok,power,")
    b=change(b,"ink_top #(.W(W),.FAULT(FAULT)) dut(.*);","""wire expiry,vote;
    wire [2:0] credit;wire [1:0] cost;
    wire reader_step=!init || enable;
    wire [5:0] lamp;wire [4:0] remaining;
    edge_reader #(.KIND(KIND)) dut(.*);""")
    # The memory is still independent and may settle even during a pause.
    # The input histories advance only on enabled reader edges.
    b=change(b,"always @(posedge clk)begin\n        fresh_key", "always @(posedge clk)if(reader_step || !run)begin\n        fresh_key")
    b=change(b,"always @(posedge clk)begin\n        if(!main_ok || !bound)", "always @(posedge clk)if(reader_step || !run)begin\n        if(!main_ok || !bound)")
    b=b[:b.index("    wire bad=")]
    return b+text(HERE/"edge_witness.svh")
def old_copy(d):
    old=d/"legacy";old.mkdir()
    files=ceiling_root.assemble(old)
    modules={}
    for file in files:
        s=text(old/file)
        for n in re.findall(r'^module (\w+)',s,re.M):modules[n]="prior_"+n
    names=[]
    for file in files:
        s=text(old/file)
        for x,y in modules.items():s=re.sub(r"\b"+x+r"\b",y,s)
        name="prior_"+Path(file).name
        (d/name).write_bytes(s.encode());names.append(name)
    return names
def compare():
    # Reuse public port declarations from the original top and generate
    # two instantiations without hierarchical references to private state.
    import ink_root
    s=text(HERE/"ink_top.sv")
    head=s[s.index("module ink_top"):s.index(");")+2]
    head=change(head,"module ink_top #(parameter integer W=5,FAULT=0)(","module enable_check #(parameter integer W=7)(")
    inputs=head[head.index("    input wire clk"):head.index("    output wire [W-1:0] program_bit")]
    inputs=change(inputs,"input wire clk,main_ok,","input wire power,step_requested,")
    # Two endpoints get independent external data transitions on low
    # phases, stable control during the active edge and a common reset.
    header="""module enable_check #(parameter integer W=7)(
"""+inputs+"""    output wire violation
);
    reg [1:0] sub=3;
    reg warm=0,en=1;
    always @($global_clock)begin
        sub<=sub+1'b1;
        if(sub==3)begin en<=!warm || step_requested;warm<=1;end
    end
    reg ready_clock=0;
    always @($global_clock)if(sub==2)ready_clock<=1;
    wire main_ok=power && ready_clock;
    wire clk=sub[1];
    wire reader_step=en;
    wire previous_clock=clk && reader_step;
"""
    extra="""    wire [W-1:0] program_bit;
    wire [1:0] assigned,ticket,step;
    wire [7:0] draft,resident;
    wire [5:0] effects,show,proposal;
    wire [2:0] event_out,stage,phase,situation,flow;
    wire closed,ready,wr,load_write,bound,confirm,launch,wants,send_cue,notice,listening,can_assign;
    wire [18:0] update,journal;
    wire seal_done,durable,open_seen,target_b,expiry;
    wire [3:0] storage_stage;
    wire [2:0] credit;wire [1:0] cost;
"""
    outputs=[]
    for definition in extra.split(';'):
        if not definition.strip():continue
        outputs+=re.sub(r"^\s*wire\s+(\[[^]]+\]\s*)?","",definition).split(",")
    other=extra
    for n in outputs:other=re.sub(r"\b"+n+r"\b","b_"+n,other)
    body="    timed_ink first(.*);\n    prior_timed_ink original(.clk(previous_clock),"
    body+=",".join(f".{n}(b_{n})" for n in outputs)+",.*);\n"
    body+="    assign violation=ready_clock && {"+",".join(outputs)+"}!={"+",".join("b_"+n for n in outputs)+"};\nendmodule\n"
    # Compare the internal data request. Only the outer adapter qualifies
    # actual programming strobes with reader_step.
    return header+extra+other+body
TASKS=[(0,0,True),(0,1,False),(0,2,False),(0,6,False),(0,7,False),
       (1,3,False),(2,4,False),(3,5,False)]
def run(d,out,files,kind,test,prove):
    eq=kind<0;name="step" if eq else f"k{kind}-t{test}"
    top="enable_check" if eq else "edge_proof"
    flags="-formal " if eq else ""
    params="" if eq else f"chparam -set KIND {kind} -set TEST {test} edge_proof"
    ys=f"""read_verilog -sv {flags}{' '.join(files)}
{params}
hierarchy -top {top}
proc -norom; flatten; opt; memory -nordff; opt; check -assert
{'clk2fflogic' if eq else 'async2sync'}; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols ref.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger ref.aig; print_stats; "+("pdr -T 92" if prove else "bmc3 -F 100 -T 43")+"; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=110)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/f"{name}.txt").write_text(log)
    frame=None
    if prove:need("Status = 1" in log and "Property proved" in log,(name,log[-540:]))
    else:
        match=re.search(r"asserted in frame (\d+)",log)
        need(match and "Status = 0" in log,(name,log[-530:]))
        frame=int(match[1])
    print(name,"proved" if prove else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,ys=ys,engine=engine,aiger=sha(d/"ref.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="edge-pdr-") as tmp:
        d=Path(tmp);prepare(d,[]);files=assemble(d);old=old_copy(d)
        for n,s in [("equivalence.sv",compare()),("monitor.sv",model())]:
            (d/n).write_text(s);(out/n).write_text(s)
        records=[run(d,out,files+["monitor.sv"],*p) for p in TASKS]
        records.append(run(d,out,files+old+["equivalence.sv"],-1,0,True))
        save(out/"audit.json",dict(inputs=pins(d,files+old+["monitor.sv","equivalence.sv"]),checks=records,abc=sha(d/"usr/bin/berkeley-abc")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
