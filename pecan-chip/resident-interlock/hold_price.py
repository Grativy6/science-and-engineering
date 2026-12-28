"""Cost, async reset reachability, and zero-delay library simulation."""
from collections import Counter
from pathlib import Path
import re,tempfile,sys,json,hashlib
from hold_root import setup,HERE,ROOT,change,pins,sha,need,execute,save
from stamp_price import reach
def project(text):
    # Internal probes are removed during mapping. Compare all other fields.
    out=[]
    for line in text.splitlines():
        fs=line.split()
        if fs[0]=="frame":fs=fs[:3]+fs[6:]
        if fs[0] in ("test","frame","begin","end","PASS"):out.append(" ".join(fs))
    return out
def price(d,files,out,name,reverse,source):
    title=name+("-B" if reverse else "-A")
    top=name+"_review"
    ys=f"""read_verilog -sv {' '.join(files)}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    m=json.loads((d/"mapped.json").read_bytes())["modules"][top]
    n=Counter(z["type"] for z in m["cells"].values())
    audit=reach(m)
    a=audit["resets"]
    need(not set(a).intersection(["helper","draft_a","draft_b","sample_ok","seen","button"]),a)
    need(all(a.get(p) for p in ["owner_live","panel_ok","policy","withdraw","replace","main_ok"]),a)
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    count=dict(cells=sum(n.values()),ff=sum(v for key,v in n.items() if key.startswith("DFF")),area=area)
    need(count["ff"]==46+(name=="shadow"),count)
    print(title,count,"owner clears",a["owner_live"],flush=True)
    fixture=change((HERE/"hold_test.sv").read_text(),"PRIMARY_review",top).replace("WINDOW","1'b0")
    (d/"fixture.sv").write_text(fixture)
    execute(d,"iverilog","-g2012","-s","hold_test","-o","gate-test","gates.v","models.v","fixture.sv")
    replay=execute(d,"vvp","gate-test",timeout=56)
    actual=project(replay)
    expected=project((source/(name+".txt")).read_text())
    diff=[j for j in range(min(len(actual),len(expected))) if actual[j]!=expected[j]]
    if diff or len(actual)!=len(expected):
        (out/(title+"-difference.txt")).write_text("\n".join(
            f"{j}\nsource {expected[j]}\nmapped {actual[j]}" for j in diff[:32]))
        need(False,(title,len(actual),len(expected),len(diff)))
    print("Equal on",len(actual),"lines",flush=True)
    return dict(name=name,reverse=reverse,count=count,connections=audit,synthesis=ys,
        gate_pin=sha(d/"gates.v"),lines=len(actual),transcript=hashlib.sha256("\n".join(actual).encode()).hexdigest())
def main(out,source):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="held-gates-") as temp:
        d=Path(temp);files=setup(d)
        models="read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v"
        execute(d,"yosys","-Q","-T","-p",models)
        rows=[]
        for rev in (False,True):
            for name in ("hold","shadow","dated"):
                rows.append(price(d,files[::-1] if rev else files,out,name,rev,source))
        save(out/"size.json",dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
           models=models,model_pin=sha(d/"models.v"),tests=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"pulses")
