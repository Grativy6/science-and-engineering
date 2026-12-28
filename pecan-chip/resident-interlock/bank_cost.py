"""Storage bound, encoding equivalence and same-library logic prices."""
from pathlib import Path
from collections import Counter
import sys,tempfile,re,json
from bank_source import HERE,ROOT,sha,save,prepare,need,execute
from bank_joint import checked,ORIGINAL
FILES=["bank_guard.sv","bank_verify.sv","bank_count.sv"]
def factors(whole,mode):
    # Compare the actual lane-zero operand mux before and after readback.
    active=whole[whole.index("    localparam IDLE"):whole.index("    wire busy=")]
    block=whole[whole.index("        always @* begin"):whole.index("        row_mac alu")]
    return f"""module factors{mode}(
    input wire [4:0] stage,input wire fused,checking,
    input wire [31:0] wt,vector,acc0,prod0,pre0,previous,g0,g1,g2,g3,fc,ig,tanh_c,
    output reg [31:0] x,y,t
);
    localparam integer k=0;localparam [31:0] ONE=32'h3f800000;
    wire [31:0] acc[0:0],prod[0:0],pre[0:0],gate[0:3];
    assign acc[0]=acc0;assign prod[0]=prod0;assign pre[0]=pre0;
    assign gate[0]=g0;assign gate[1]=g1;assign gate[2]=g2;assign gate[3]=g3;
{active}{block}endmodule
"""
def generate(d):
    guard=(HERE/FILES[0]).read_text()
    rules=guard[guard.index("    localparam"):guard.index("    always @(posedge")]
    (d/"rules.sv").write_text("""module bank_rules(
    input wire reset_n,advance,request,ack_h,ack_c,input wire [12:0] write_addr,
    input wire use_prev,use_new,use_cell,hbank,cbank,input wire [11:0] hrow,crow,job,col,
    input wire lost,input wire [11:0] filled,input wire [1:0] position,output wire bad_now
);
    localparam integer EXACT=1;
"""+rules+"endmodule\n")
    s=(HERE/FILES[2]).read_text()
    (d/"counters.sv").write_text(s[:s.index("module bank_walk;")])
    (d/"walk.sv").write_text(s[s.index("module bank_walk;"):])
    whole=ORIGINAL[-1].read_text()
    (d/"operands.sv").write_text(factors(whole,0)+factors(checked(whole),1))
    return FILES[:2]+["rules.sv","counters.sv","operands.sv"]
def run_proofs(d,out,files):
    head="read_verilog -sv "+" ".join(files)+"\n"
    log=execute(d,"iverilog","-g2012","-s","bank_walk","-o","walk",*files,"walk.sv")
    log+=execute(d,"vvp","walk")
    need("PASS 7480" in log,log)
    (out/"walk.txt").write_text(log)
    programs={}
    for key in ("separate","reset1","step1","reset2","step2"):
        if key=="separate":
            ys=head+"hierarchy -top bank_distinct\nproc; flatten; opt; check -assert\nsat -set pair 1 -prove distinct 1"
        else:
            style=int(key[-1])
            cond="-set-at 1 reset_n 0" if key.startswith("reset") else "-set-at 1 relation 1"
            ys=head+f"""chparam -set STYLE {style} bank_equal
hierarchy -top bank_equal
proc; flatten; opt; check -assert
sat -seq 2 {cond} -prove same 1 -prove-skip 1"""
        log=execute(d,"yosys","-Q","-T","-p",ys)
        record=log[log.rfind("Executing SAT pass"):]
        (out/(key+".txt")).write_text(record)
        need("no model found: SUCCESS!" in record,key)
        programs[key]=ys
        print("PASS",key,flush=True)
    return programs
def mapped(d,files,name,style,rev):
    option=f"chparam -set STYLE {style} bank_watcher" if name=="bank_watcher" else ""
    source=list(reversed(files)) if rev else files
    ys=f"""read_verilog -sv {' '.join(source)}
{option}
synth -top {name} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    m=json.loads((d/"mapped.json").read_bytes())["modules"][name]
    counts=Counter(c["type"] for c in m["cells"].values())
    need(not any(x.startswith("$") for x in counts),"unmapped")
    ff=sum(n for key,n in counts.items() if key.startswith("DFF"))
    expected=(15-style) if name=="bank_watcher" else int(name=="bank_verify")
    need(ff==expected,(name,style,ff))
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    print(name,style,rev,"FF",ff,"cells",sum(counts.values()),"area",area,flush=True)
    return dict(name=name,style=style,reverse=rev,ff=ff,cells=sum(counts.values()),area=area,script=ys)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="pair-area-") as wd:
        d=Path(wd);prepare(d,[HERE/p for p in FILES])
        files=generate(d);programs=run_proofs(d,out,files)
        sizes=[]
        for order in (False,True):
            for n,st in (("bank_watcher",0),("bank_watcher",1),("bank_watcher",2),("bank_verify",0),("factors0",0),("factors1",0)):
                sizes.append(mapped(d,files,n,st,order))
        save(out/"cost.json",dict(inputs={n:sha(d/n) for n in files+["walk.sv"]},proofs=programs,sizes=sizes,
            library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
