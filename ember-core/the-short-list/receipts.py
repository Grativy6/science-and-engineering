"""Test the optional receipt filter separately and in front of the compact reader."""
from assemble_list import HERE, Path, sys, json, old, sources, need, tempfile
import subprocess, collections


def check(tmp):
    guard=HERE/"next_receipt.sv"
    def binary(dir_name,top,files):
        root=tmp/dir_name
        root.mkdir(exist_ok=True)
        unit=old.build(root,32,top,list(map(str,files)))
        return json.loads(old.run(root,unit))

    transitions=binary("table","port_probe",[guard,HERE/"port_probe.sv",HERE/"transitions.cpp"])
    need(transitions=={"transitions":524288,"request_edges":1},"transition domain")

    net=tmp/"net.json"
    cmd=(f"read_verilog -sv {guard}; hierarchy -check -top next_receipt; proc; opt; check -assert; "
         f"write_json {net}")
    subprocess.run(["yosys","-q","-p",cmd],cwd=tmp,check=True,timeout=90)
    cells=json.loads(net.read_bytes())["modules"]["next_receipt"]["cells"]
    counts=collections.Counter(v["type"] for v in cells.values())
    need(not any("mem" in n or "latch" in n for n in counts),"optional state storage")
    state=sum(len(cell["connections"]["Q"]) for cell in cells.values() if "dff" in cell["type"])
    need(state==2,"live receipt state")
    (tmp/"full").mkdir()
    files=sources(32,tmp/"full"/"source")+[guard,HERE/"route_test.sv",HERE/"route_test.cpp"]
    rows=binary("full","route_test",files)
    print("PASS",transitions,"state bits",state,"abstract ops",sum(counts.values()),"traces",len(rows))
    return dict(**transitions,operations=counts,state_bits=state,trials=rows)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="receipt-lab-") as td:
        result=check(Path(td))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
