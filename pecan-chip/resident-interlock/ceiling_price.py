"""Measure the installed reader against the same visible storage port."""
from ceiling_root import *
from ink_size import build,wrapper,gated
from seven_run import normal,digest,vectors
from ceiling_run import cases
def installed(index):
    body=change(wrapper(),"ink_top #(.W(W)) reader(",f"timed_ink #(.W(W),.STYLE({index})) reader(.expiry(),.cost(),.credit(),")
    return body
def main(out,archive):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="clock-age-") as temp:
        d=Path(temp);prepare(d,[]);files=assemble(d)+["seated.sv"]
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        stimulus=vectors(list(cases()));fixture=normal(gated())
        rows=[]
        for i in (0,1,4):
            (d/"seated.sv").write_text(installed(i));name=NAMES[i]
            (d/"w7f0.txt").write_bytes((archive/(name+".txt")).read_bytes())
            for rev in (False,True):
                r=build(d,files,out,"installed_ink",7,rev,d,fixture=fixture,stimulus=stimulus)
                rows.append(dict(**r,variant=name,wrapper=sha(d/"seated.sv")))
                print(name,rev,r["ff"],r["cells"],r["area"],flush=True)
        save(out/"size.json",dict(inputs=pins(d,files[:-1]),bench=digest(fixture),drive=digest(stimulus),
             abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib"),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"series")
