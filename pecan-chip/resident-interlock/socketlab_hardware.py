"""Clocked changeover proof and two forms of the video-inspired selector."""
from socketlab_run import *
from lampname_root import prepare
from collections import Counter
import re
def formal(d,out,t):
    script=f"""read_verilog -formal -sv lampname.sv socketlab.sv socketlab_monitor.sv
chparam -set TEST {t} socket_audit
hierarchy -top socket_audit
proc -norom; flatten; opt; check -assert; async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols check.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    cmd="read_aiger check.aig; print_stats; "+("pdr -T 48" if not t else "bmc3 -F 28 -T 23")+"; print_status"
    log=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd,timeout=60))
    (out/f"rule-{t}.txt").write_text(log)
    frame=None
    if t:
        hit=re.search("asserted in frame ([0-9]+)",log)
        need(hit and "Status = 0" in log,(t,log[-400:]));frame=int(hit[1])
    else:need("Property proved" in log and "Status = 1" in log,log[-320:])
    print(t,"proved" if not t else f"witness {frame}")
    return dict(script=script,check=cmd,frame=frame,aig=sha(d/"check.aig"))
def map_block(d,top):
    script=f"""read_verilog -sv lampname.sv socketlab.sv
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
rename {top} mapped_{top}
write_json {top}.json
write_verilog -noattr mapped_{top}.v"""
    s=execute(d,"yosys","-Q","-T","-p",script)
    net=read(d/(top+".json"))["modules"]["mapped_"+top]
    counts=Counter(c["type"] for c in net["cells"].values())
    need(not any(t.startswith(("$","LAT")) for t in counts),"unmapped")
    r=dict(ff=sum(q for t,q in counts.items() if t.startswith("DFF")),total=sum(counts.values()),
       area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",s)[1]),
       cells=dict(counts),script=script,net=sha(d/("mapped_"+top+".v")))
    print(top,r["total"],"cells",r["ff"],"FF",r["area"],"area",dict(counts) if r["total"]<10 else "")
    return r
COMPARE="""module switch_table;
    reg [2:0] p;
    wire x,y;
    integer n;
    socket_pick four(p[2],p[1],p[0],x);
    mapped_socket_pick mapped(p[2],p[1],p[0],y);
    initial for(n=0;n<8;n=n+1)begin
        p=n;#1;
        if(x!==y || x!==(p[2]?p[0]:p[1]))$fatal(1,"selector");
        $display("gate %b %b %b",p,x,y);
    end
endmodule
"""
def main(out,base):
    out.mkdir();tests,vec=schedule(prove(base/"ledger"))
    with tempfile.TemporaryDirectory(prefix="seat-map-") as tmp:
        d=Path(tmp);prepare(d,[])
        fs=["lampname.sv","socketlab.sv","socketlab_monitor.sv","socketlab_trial.sv"]
        for f in fs:(d/f).write_bytes((HERE/f).read_bytes())
        checks=[formal(d,out,t) for t in range(7)]
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        cost={k:map_block(d,k) for k in ("socket_pick","lampname_check","socket_reader")}
        (d/"truth.sv").write_text(COMPARE)
        execute(d,"iverilog","-g2012","-s","switch_table","-o","sim","models.v","socketlab.sv","mapped_socket_pick.v","truth.sv")
        truth=execute(d,"vvp","sim");(out/"table.txt").write_text(truth)
        need(len(truth.splitlines())==8,"coverage")
        (d/"check.sv").write_text(text(d/fs[-1]).replace("socket_reader dut","mapped_socket_reader dut"))
        (d/"cases.txt").write_text(vec)
        execute(d,"iverilog","-g2012","-s","socket_trial","-o","sim","models.v","mapped_socket_reader.v","check.sv")
        s=execute(d,"vvp","sim")
        stats=score(s,tests)
        trim=lambda x:[q for q in x.splitlines() if q.startswith("obs ")]
        need(trim(s)==trim(text(base/"rtl/output.txt")),"gate equivalence")
        save(out/"hardware.json",dict(inputs=pins(d,fs+["truth.sv","cases.txt"]),cost=cost,proof=checks,
            cells=sha(d/"cells.lib"),logic=sha(d/"usr/bin/berkeley-abc"),table=digest(truth),stats=stats))
        print("PASS mapped changeover and all eight selector combinations",stats)
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),ROOT)
