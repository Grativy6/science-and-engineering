"""Probe same-rate return links. Reuse the actual gate and compare full trace pairs."""
from pathlib import Path
import re,sys,tempfile,json,shutil,itertools
from collections import Counter
from review_sources import HERE,BASE,prepare,execute,save,tap,need,sha
def harness(d):
    s=(HERE/"review_test.sv").read_text()
    s=s[:s.index("    task automatic scenario")]
    s=s.replace("parameter integer FAULT=0, CLOCKS=8","parameter integer FAULT=0, CLOCKS=8, CODE=0, ECHO=0")
    s=s.replace("reg [5:0] policy,withdraw,seen;","reg [5:0] policy,withdraw,probe;\n    wire [5:0] seen;")
    s=s.replace("withdraw=0;seen=0;","withdraw=0;probe=0;")
    s=s.replace("visible_at_press;","visible_at_press;")
    (d/"surface_bench.sv").write_text(s+(HERE/"surface_test.svh").read_text())
    ref=(HERE/"review_proof.sv").read_text()
    src=ref[:ref.index("    function automatic")]
    src=src.replace("    review #(.STYLE(1)) snapshot(",'''    wire [5:0] from_link;
    panel_link #(.CODE(TEST)) test_link(seen,sh2,from_link);
    review #(.STYLE(1)) snapshot(.seen(from_link),''')
    src+="    assign violation=!pairs_ok || !drafts_ok;\nendmodule\n"
    (d/"surface_proof.sv").write_text(src)
def test(d,files,out,code,echo):
    execute(d,"iverilog","-g2012","-s","review_test",f"-Preview_test.CODE={code}",f"-Preview_test.ECHO={echo}",
            "-o","test",*files,"surface_bench.sv")
    log=execute(d,"vvp","test")
    (out/f"test-{code}-{echo}.txt").write_text(log)
    need("PASS " in log,"incomplete")
    def rows(label):
        return [list(map(int,l.split()[1:])) for l in log.splitlines() if l.startswith(label+" ")]
    wiring=rows("wiring")
    need(len(wiring)==384,"wiring")
    outcomes=Counter()
    for i,j,physical,seen,spent,result in wiring:
        need(spent==bool(result),"spend")
        if not result:outcomes["withheld"]+=1
        elif physical==result:outcomes["correct"]+=1
        elif physical in (1,2,4,8,16,32):outcomes["wrong_card"]+=1
        else:outcomes["invalid_card"]+=1
    display=rows("display")
    need(len(display)==14,"pair")
    if echo:
        # Omit the hidden wiring name and the true surface, retain every
        # observation available to the upstream controller.
        view=lambda seq:[r[:2]+r[3:6]+r[7:] for r in seq]
        need(view(display[:7])==view(display[7:]),"echo pair should coincide")
        need(outcomes==dict(correct=6,wrong_card=30,invalid_card=348),"echo")
    else:need(outcomes==dict(correct=6,withheld=378),"observed")
    result=dict(encoder=code,echo=echo,events=display,decisions=outcomes)
    if not echo:
        words=[[None]*12 for _ in range(64)]
        for i,j,k,value in rows("suffix"):words[j][2*i+k]=int(bool(value))
        need(all(x is not None for word in words for x in word),"missing suffix")
        total=len({tuple(row) for row in words})
        relative=[len({tuple(row[2*i:2*i+2]) for row in words}) for i in range(6)]
        need(total==(7 if code==3 else 8) and set(relative)=={2 if code==3 else 3},"profiles")
        result.update(classes=total,per_request=relative,words=words)
    print(code,echo,outcomes,flush=True)
    return result
def formal(d,files,out,code):
    ys=f"""read_verilog -sv {' '.join(files)} surface_proof.sv
chparam -set TEST {code} review_proof
hierarchy -top review_proof
proc; flatten; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols pins.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    cmd="read_aiger pins.aig; print_stats; "+("bmc3 -F 50 -T 23" if code==3 else "pdr -T 32")+"; print_status"
    r=re.sub(r'\x1b\[[0-9;]*m','',execute(d,"./usr/bin/berkeley-abc","-c",cmd))
    (out/f"link-{code}.txt").write_text(r)
    if code==3:need("Status = 0" in r and "asserted in frame" in r,r[-550:])
    else:need("Status = 1" in r and "Property proved" in r,r[-550:])
    return dict(source=ys,command=cmd,aig=sha(d/"pins.aig"))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="surface-") as td:
        d=Path(td)
        source=BASE+[HERE/"review_test.sv",HERE/"review_proof.sv",HERE/"panel_link.sv",HERE/"surface_test.svh"]
        prepare(d,source);files=tap(d)+["panel_link.sv"]
        harness(d)
        result=dict(inputs={p.name:sha(p) for p in source+[d/"roles_tap.sv",d/"surface_bench.sv",d/"surface_proof.sv"]})
        result['tests']=[test(d,files,out,c,echo) for c,echo in [(0,0),(0,1),(1,0),(2,0),(3,0)]]
        result["formal"]=[formal(d,files,out,k) for k in (1,2,3)]
        print("PASS feedback comparisons and blank-collapse failure",flush=True)
        save(out/"surface.json",result)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
