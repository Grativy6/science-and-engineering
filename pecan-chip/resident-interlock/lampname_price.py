"""Map the two independent observation ports and the consumer of verified replies."""
from lampname_root import *
import lampname_capture as cap,lampname_delivery as delivery
from collections import Counter
import re,json
def synth(d,src,top,n,key):
    option=f"chparam -set ID {n} lampname_origin\n" if n else ""
    script=f"""read_verilog -sv {' '.join(src)}
{option}hierarchy -top {top}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
rename {top} {key}
write_json chip.json
write_verilog -noattr {key}.v"""
    s=execute(d,"yosys","-Q","-T","-p",script)
    net=json.loads((d/"chip.json").read_bytes())["modules"][key]
    ports=net["ports"];fixed=[]
    if n:
        fixed=ports["statement"]["bits"][5:7]
        need(fixed==(["1","0"] if n==1 else ["0","1"]),"hardware slot")
        need({p for p,v in ports.items() if v["direction"]=="input"}==
             {"clk","run","arm","release_req","target","challenge","driver","eye"},"endpoint inputs")
    t=Counter(c["type"] for c in net["cells"].values())
    need(not any(c.startswith(("$","LAT")) for c in t),"unmapped")
    r=dict(ff=sum(v for k,v in t.items() if k.startswith("DFF")),cells=len(net["cells"]),
           area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",s)[1]))
    print(key,r,"constant bits low first",fixed,flush=True)
    return dict(name=key,price=r,constant=fixed,script=script,net=sha(d/(key+".v")))
def main(out,base):
    out.mkdir()
    pub,tests=delivery.build(base)
    nonce=json.loads((base/"pins/turns.json").read_bytes())
    items=list(previous_run.cases())
    with tempfile.TemporaryDirectory(prefix="paired-cells-") as tmp:
        d=Path(tmp);prepare(d,[])
        fs=assemble(d);fs.remove("lampname.sv")
        src=["lampname.sv","gleam_receipt.sv"]
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        mapped=[synth(d,src,"lampname_origin",1,"module_a"),synth(d,src,"lampname_origin",2,"module_b"),
                synth(d,src,"lampname_check",0,"pair_reader")]
        x=change(fixture(),"lampname_origin #(.ID(1)) one","module_a one")
        x=change(x,"lampname_origin #(.ID(2)) two","module_b two")
        (d/"test.sv").write_text(x);(d/"events.txt").write_text(vectors(items,nonce))
        execute(d,"iverilog","-g2012","-s","lampname_trial","-o","sim",*fs,"test.sv","models.v","module_a.v","module_b.v")
        raw=execute(d,"vvp","sim",timeout=160)
        cap.parse(raw,items,nonce)
        log="\n".join(l for l in raw.splitlines() if l.startswith("origin "))+"\n"
        need(log==text(base/"pins/origin.txt"),"gate statements")
        (d/"mail.sv").write_text(change(text(HERE/"lampname_trial.sv"),"lampname_check dut","pair_reader dut"))
        (d/"delivery.txt").write_text(delivery.stimuli(tests))
        execute(d,"iverilog","-g2012","-s","lampname_trial","-o","sim","models.v","pair_reader.v","mail.sv")
        receipt=execute(d,"vvp","sim");nums=delivery.evaluate(receipt,tests)
        norm=lambda s:[l for l in s.splitlines() if l.startswith(("read ","PASS "))]
        need(norm(receipt)==norm(text(base/"delivery/verdicts.txt")),"verifier gates")
        save(out/"cost.json",dict(mapped=mapped,stats=nums,statements=digest(log),receipt=digest("\n".join(norm(receipt))),
            logic=sha(d/"usr/bin/berkeley-abc"),cells=sha(d/"cells.lib")))
        print("PASS both mapped modules and receipt reader",nums)
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),ROOT)
