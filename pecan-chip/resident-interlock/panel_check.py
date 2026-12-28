"""Compare independent pair confirmation with a generic approval given to the same proposal."""
from pathlib import Path
from role_build import SOURCES
from echo_build import HERE,need,save,execute,sha
import sys,tempfile,shutil
def analyze(log):
    data={};stats=[]
    for line in log.splitlines():
        if line.startswith("pair "):
            x,a,p,address,policy,vote,proposed,wrote,result=map(int,line.split()[1:])
            key=f"{x}-{a}-{p}"
            need(key not in data,key)
            need(proposed==(1<<p if p<6 else 0) and bool(wrote)==bool(result),key)
            expected=proposed if vote and (x==2 or a==p) else 0
            need(result==expected,key)
            data[key]=[address,policy,vote,proposed,wrote,result]
        if line.startswith("summary "):stats.append(list(map(int,line.split()[1:])))
    need(len(data)==196 and stats==[[0,0,0,49],[1,6,0,43],[2,6,30,13],[3,6,0,43]],stats)
    # Same gate inputs, different correctness. Ask, guide or perform for A
    # all look the same to a panel that simply forwards the writer's choice.
    for p in range(6):
        need(len({tuple(data[f"2-{x}-{p}"]) for x in range(6)})==1,p)
    return dict(trials=data,summary=stats)
def run(out):
    out.mkdir()
    test=(HERE/"role_test.sv").read_text().split(chr(96)+"include")[0]
    head=(HERE/"role_sequences.svh").read_text().split("    task automatic scene")[0]
    s=test+head+(HERE/"role_panel.svh").read_text()
    with tempfile.TemporaryDirectory(prefix="panel-") as wd:
        d=Path(wd)
        for p in SOURCES:shutil.copyfile(p,d/p.name)
        (d/"bench.sv").write_text(s)
        execute(d,"iverilog","-g2012","-s","role_test","-o","trial",*[f.name for f in SOURCES],"bench.sv")
        log=execute(d,"vvp","trial")
        result=analyze(log)
        (out/"test.txt").write_text(log)
        save(out/"results.json",dict(**result,fixture=sha(d/"bench.sv")))
        print("PASS 196 comparisons",result["summary"])
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
