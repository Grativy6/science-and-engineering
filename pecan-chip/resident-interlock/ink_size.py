"""Compare matched integrated reader ports and storage adapter logic.
Physical nonvolatile arrays, external observer and macro timing are extra.
"""
from ink_root import *
from ink_cases import cases,vectors,bench,OUT
from ink_run import digest
from stamp_price import reach
from writer_price import fanout
from collections import Counter
import json,re
HIDDEN=("ticket","resident","wr","update","journal","proposal","flow","stage","phase","situation",
        "listening","notice","launch","wants","send_cue","storage_stage","target_b","step","seal_done","durable","open_seen")
def wrapper():
    x=text(HERE/"ink_top.sv")
    top=x[x.index("module ink_top #"):x.index(");")+2]
    for a,b in (("module ink_top #","module installed_ink #"),("assigned,ticket","assigned"),
        ("draft,resident","draft"),("ready,wr,closed","ready,closed"),
        ("output wire [18:0] update,journal,",""),("effects,proposal,show","effects,show")):
        top=change(top,a,b)
    top=top[:top.index("    output wire [2:0] event_out,stage")]+"    output wire [2:0] event_out\n);\n"
    return top+"    ink_top #(.W(W)) reader("+",".join("."+n+"()" for n in HIDDEN)+",.*);\nendmodule\n"
def gated():
    source=bench()
    src=change(source,"ink_top #(.W(W),.FAULT(FAULT)) system_under_test(.*);","installed_ink system_under_test(.*);")
    src=change(src,"    reg [1:0] held;","".join(f"    assign {k}=0;\n" for k in HIDDEN)+"    reg [1:0] held;")
    src=change(src,"seen!=proposal || !sample_ok || !open_seen","seen!=show || !sample_ok")
    return change(src,"!cmd_ready || !wr || !granted","!cmd_ready || !granted")
def project(log,w):
    mask=0
    for name,n in OUT:
        width=w if n==0 else n
        mask=(mask<<width)+(0 if name in HIDDEN else (1<<width)-1)
    data=[]
    for line in log.splitlines():
        f=line.split()
        if not f:continue
        if f[0]=="edge":data.append(" ".join(f[1:3]+[format(int(f[3],16)&mask,"x")]+f[4:]))
        elif f[0]=="result":data.append(" ".join(f[1:4]+f[5:]))
        elif f[0]=="PASS":data.append(line)
    return "\n".join(data)
def build(d,files,out,top,w,rev,source,fixture=None,stimulus=None):
    ys=f"""read_verilog -sv {' '.join(files[::-1] if rev else files)}
chparam -set W {w} {top}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    m=json.loads((d/"mapped.json").read_bytes())["modules"][top]
    c=Counter(cell["type"] for cell in m["cells"].values())
    need(not any(n.startswith("$") for n in c),c)
    ff=sum(num for kind,num in c.items() if kind.startswith("DFF"))
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    need(len(m["ports"]["program_bit"]["bits"])==w and len(m["ports"]["reading"]["bits"])==w,"bank")
    cones=reach(m)
    bad={"occupied","ack","cmd_ready","reading","readable","contact","sample_ok","helper","u","v","seen","button"}
    need(not bad.intersection(cones["resets"]),(top,w,cones["resets"]))
    print(top,w,int(rev),ff,sum(c.values()),area,flush=True)
    r=dict(top=top,width=w,rev=rev,script=ys,ff=ff,cells=sum(c.values()),area=area,gate=sha(d/"gates.v"),contacts=cones)
    if top=="installed_ink":
        trace=fanout(m,("helper","draft_a","draft_b","relay","suggestion","back","reading","button","contact","owner_live"))
        need(all(trace[k]==["draft"] for k in ("helper","draft_a","draft_b")),"helper")
        need(not any(trace[k] for k in ("relay","back","suggestion")),"untrusted")
        need(all("effects" in trace[k] for k in ("reading","button","contact","owner_live")),"dead gate")
        r["fanout"]=trace
        (d/"bench.sv").write_text(gated() if fixture is None else fixture)
        (d/"commands.txt").write_text(vectors(list(cases(w))) if stimulus is None else stimulus)
        execute(d,"iverilog","-g2012","-s","ink_trial",f"-Pink_trial.W={w}","-o","sim","models.v","gates.v","bench.sv")
        observed=project(execute(d,"vvp","sim",timeout=95),w)
        expected=project(text(source/f"w{w}f0.txt"),w)
        if observed!=expected:
            diff=[(i,a,b) for i,(a,b) in enumerate(zip(expected.splitlines(),observed.splitlines())) if a!=b]
            (out/f"mismatch-{w}-{int(rev)}.txt").write_text("\n".join(str(row) for row in diff[:12]))
            need(False,(top,w,rev,len(diff)))
        print("PASS projected clock edges",len(observed.splitlines()),flush=True)
        r["signature"]=digest(observed)
    return r
def main(out,source):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="storage-prices-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["installed.sv"]
        (d/"installed.sv").write_text(wrapper())
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        rows=[build(d,files,out,top,w,rev,source) for rev in (False,True)
            for w in (2,3,5) for top in ("ink_store","installed_ink")]
        save(out/"size.json",dict(inputs=pins(d,files),bench=digest(gated()),abc=sha(d/"usr/bin/berkeley-abc"),
            library=sha(d/"cells.lib"),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"first")
