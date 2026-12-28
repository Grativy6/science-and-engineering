"""Expose the original prepared pair in a temporary build. Do not change the writer."""
from echo_build import HERE,CORE,need,sha,execute,prepare,save
from pathlib import Path
import shutil
BASE=[*CORE[:4],HERE/"review.sv"]
def tap(d):
    text=(HERE/"roles.sv").read_text()
    for old,new in [
        ("module roles #","module roles_tap #"),
        ("    input wire clk,main_ok","    output wire [2:0] prepared_pair,\n    input wire clk,main_ok"),
        ("    wire prepared;","    wire prepared;\n    assign prepared_pair=prepared ? target:3'b0;")]:
        need(text.count(old)==1,old)
        text=text.replace(old,new)
    (d/"roles_tap.sv").write_text(text)
    return [p.name for p in BASE]+["roles_tap.sv"]
def sim(d,files,i):
    execute(d,"iverilog","-g2012","-s","review_test",f"-Preview_test.FAULT={i}","-o","test",*files,"review_test.sv")
    result=execute(d,"vvp","test",timeout=80)
    need(f"PASS {i} " in result,"incomplete")
    return result
if __name__=="__main__":
    import sys,tempfile
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for p in BASE+[HERE/"review_test.sv"]:shutil.copyfile(p,d/p.name)
        result=sim(d,tap(d),int(sys.argv[1]))
        print("\n".join(l for l in result.splitlines() if not l.startswith("sample")))
