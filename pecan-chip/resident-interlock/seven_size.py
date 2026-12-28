"""Matched clocked replay of the installed circuit plus a separately priced readout."""
from seven_root import *
from seven_run import all_inputs,vectors,normal,gated,digest,count_table
from ink_size import build,wrapper
from collections import Counter
import re
def observer(d,out,files,rev):
    ys=f"""read_verilog -sv {' '.join(files[::-1] if rev else files)}
synth -top seven_read -flatten -noabc -nofsm
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    m=json.loads((d/"mapped.json").read_bytes())["modules"]["seven_read"]
    c=Counter(z["type"] for z in m["cells"].values())
    need(not any(k.startswith(("DFF","LAT","$")) for k in c),"observer registers")
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    execute(d,"iverilog","-g2012","-s","check","-o","gobs","models.v","gates.v","observer.sv")
    s=execute(d,"vvp","gobs")
    need([list(map(int,l.split()[1:])) for l in s.splitlines() if l.startswith("read ")]==
          [[i,who(i)] for i in range(128)],"readout")
    print("seven_read",rev,sum(c.values()),area,"128 responses",flush=True)
    return dict(top="seven_read",rev=rev,cells=sum(c.values()),area=area,ff=0,script=ys,gate=sha(d/"gates.v"))
def main(out,source):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="named-memory-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["installed.sv"]
        (d/"installed.sv").write_text(wrapper())
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        count_table(d)
        fixture=normal(gated());stim=vectors(all_inputs()["normal"][0])
        (d/"w7f0.txt").write_bytes((source/"normal.txt").read_bytes())
        rows=[]
        for rev in (False,True):
            for top in ("ink_store","installed_ink"):
                rows.append(build(d,files,out,top,7,rev,d,fixture=fixture,stimulus=stim))
            rows.append(observer(d,out,files,rev))
        save(out/"size.json",dict(inputs=pins(d,files),bench=digest(fixture),abc=sha(d/"usr/bin/berkeley-abc"),
            library=sha(d/"cells.lib"),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"trials")
