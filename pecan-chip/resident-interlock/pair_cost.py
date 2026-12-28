"""Separate mapped comparison of read steering and parity. RAM remains a cut."""
from pair_build import HERE,ROOT,save,need,sha,execute
from echo_build import prepare
from pathlib import Path
import tempfile,json,re,sys
from collections import Counter
def map_one(d,top,width,order):
    spec=f"chparam -set SPLIT {width-1} -set W {width} pair_check" if width else ""
    sources="pair_bus.sv bank_verify.sv" if not order else "bank_verify.sv pair_bus.sv"
    ys=f"""read_verilog -sv {sources}
{spec}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json gates.json"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    net=json.loads((d/"gates.json").read_bytes())["modules"][top]
    if width:need(all(len(net["ports"][n]["bits"])==width for n in ("check_in","check_out")),width)
    c=Counter(v["type"] for v in net["cells"].values())
    need(not any(k.startswith(("$","DFF","LAT")) for k in c),c)
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    row=dict(top=top,bits=width,side_bits=width*4984,cells=sum(c.values()),area=area,order=order)
    print(row,flush=True)
    return dict(**row,script=ys)
def main(out):
    with tempfile.TemporaryDirectory(prefix="pair-xors-") as wd:
        d=Path(wd);files=["pair_bus.sv","bank_verify.sv"]
        prepare(d,[HERE/n for n in files])
        rows=[map_one(d,"pair_check" if n else "pair_bus",n,rev) for rev in (False,True) for n in (0,1,2)]
        save(out,dict(inputs={n:sha(d/n) for n in files},abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib"),blocks=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
