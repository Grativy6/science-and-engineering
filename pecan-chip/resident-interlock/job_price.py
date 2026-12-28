"""Price the independent map and integrated grant. Replay mapped models."""
from job_root import setup,HERE,ROOT,NAMES,lower,change,pins,save,need,execute,sha
from stamp_price import reach
from collections import Counter
from pathlib import Path
import sys,tempfile,hashlib,re,json
def output(log):
    keep=("test ","begin ","row ","end ","PASS ")
    return "\n".join(line for line in log.splitlines() if line.startswith(keep))
def fingerprint(log):return hashlib.sha256(output(log).encode()).hexdigest()
def build(d,out,files,mode,reverse,top,source):
    name=NAMES[mode]
    which=name+("-B" if reverse else "-A")+"-"+top
    ys=f"""read_verilog -sv {' '.join(files)}
chparam -set MODE {mode} {top}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    net=json.loads((d/"mapped.json").read_bytes())["modules"][top]
    parts=Counter(v["type"] for v in net["cells"].values())
    count=dict(cells=sum(parts.values()),ff=sum(n for t,n in parts.items() if t.startswith("DFF")),
               area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]))
    audit=reach(net)
    need(count["ff"]==(46 if top=="job_gate" else 0)+(2 if mode==1 else 3),count)
    need(not set(audit["resets"]).intersection(["back","suggestion","helper","draft_a","draft_b","sample_ok","seen","button"]),audit)
    need("cancel_name" in audit["resets"],"contact")
    # Verify no model hint or presence input reaches any mapped logic.
    used={bit for c in net["cells"].values() for pin,bits in c["connections"].items()
            if c["port_directions"][pin]=="input" for bit in bits}
    need(not any(bit in used for n in ("back","suggestion") for bit in net["ports"][n]["bits"]),"hint fanout")
    r=dict(name=name,top=top,reversed=reverse,count=count,audit=audit,script=ys,gate_pin=sha(d/"gates.v"))
    print(which,count,flush=True)
    if top=="job_gate":
        bench=change((HERE/"job_test.sv").read_text(),"job_gate #(.MODE(MODE)) dut","job_gate dut")
        (d/"fixture.sv").write_text(bench)
        execute(d,"iverilog","-g2012","-s","job_test",f"-Pjob_test.MODE={mode}","-o","sim","models.v","gates.v","fixture.sv")
        actual=execute(d,"vvp","sim",timeout=65)
        source_log=(source/(name+".txt")).read_text()
        if output(source_log)!=output(actual):
            a,b=output(source_log).splitlines(),output(actual).splitlines()
            errs=[(j,x,y) for j,(x,y) in enumerate(zip(a,b)) if x!=y]
            (out/(which+"-difference.txt")).write_text("\n".join(f"{j}\nRTL {x}\nNET {y}" for j,x,y in errs[:12]))
            need(False,(which,len(a),len(b),len(errs)))
        r["transcript"]=fingerprint(actual)
        print("Equal including all map states",flush=True)
    return r
def main(out,source):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="names-price-") as wd:
        d=Path(wd);files=setup(d)
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        rows=[]
        for rev in (False,True):
            for mode in (0,1):
                for top in ("job_map","job_gate"):
                    rows.append(build(d,out,files[::-1] if rev else files,mode,rev,top,source))
        save(out/"size.json",dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
            model_pin=sha(d/"models.v"),bound=lower(),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"trial")
