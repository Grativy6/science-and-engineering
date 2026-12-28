"""Map the entire installed gate and check its post-contact record on the same fixtures."""
from light_root import *
import light_run as sim,click_price,click_root,press_price
import re,json
SET=("prior","all","quorum")
def top(name):
    if name=="prior":return click_price.top("first")
    body=press_price.top()
    body=change(body,"    output wire [W-1:0] program_bit,",EXTRA+"\n    output wire [W-1:0] program_bit,")
    return change(body,"edge_reader #(.W(W)) reader(",f"light_reader #(.W(W),.KIND({MODES.index(name)})) reader(.may_program(),")
def trial():
    s=change(sim.fixture(),"    light_reader #(.KIND(KIND)) dut(.*);","""    installed_ink dut(.*);
    assign lamp=effects;
    assign vote=confirm;
    assign phase=0;
    assign remaining=0;
    assign may_program=0;""")
    # All fields consumed by the observer are wired on the installed boundary.
    return change(s,'                    if(duplicate && KIND==0 && may_program)$fatal(1,"duplicate");',
           '''                    if(idx>0)$display("bus %h",{recorded,known,unanimous,matched,duplicate,card,reports,
                       quality,separate,assigned,can_assign,draft,ready,closed,load_write,bound,confirm,
                       show,event_out,program_bit,lamp});''')
def stream(log):
    records=[x for x in log.splitlines() if x.startswith(("end ","view "))]
    fields=[x[4:] for x in log.splitlines() if x.startswith("bus ")]
    need(not any("x" in x or "z" in x for x in fields),"floating inputs")
    return digest("\n".join(records)),digest("\n".join(fields)),len(fields)
def main(out,source):
    out.mkdir();results=[];versions={};items=list(sim.cases());drive=sim.vectors(items)
    for name in SET:
        with tempfile.TemporaryDirectory(prefix="light-price-") as tmp:
            d=Path(tmp);prepare(d,[])
            fs=(click_root.assemble(d) if name=="prior" else assemble(d))+["mounted.sv"]
            (d/"mounted.sv").write_text(top(name))
            files=fs.copy()
            if name!="prior":
                kind=MODES.index(name)
                (d/"trial.sv").write_text(trial());(d/"events.txt").write_text(drive)
                files+=["trial.sv","events.txt"]
                execute(d,"iverilog","-g2012","-s","light_trial",f"-Plight_trial.KIND={kind}","-o","rtl",*fs,"trial.sv")
                original=execute(d,"vvp","rtl",timeout=100)
                expected=stream(original)
                need(expected[0]==stream(text(source/(name+".txt")))[0] and
                      expected[2]==sum(len(s)-1 for _,s,_ in items),"installed version")
            versions[name]=pins(d,files)
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            lib=sha(d/"cells.lib");abc=sha(d/"usr/bin/berkeley-abc")
            for reverse in (False,True):
                script=f"""read_verilog -sv {' '.join(fs[::-1] if reverse else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json installed.json
write_verilog -noattr mounted.v"""
                log=execute(d,"yosys","-Q","-T","-p",script)
                m=json.loads((d/"installed.json").read_bytes())["modules"]["installed_ink"]
                layout=click_price.structure(m)
                bad={"face","right_id","broken","bad_primary","bad_l","bad_r","illuminate","extinguish","claim_split"}
                need(not (bad & m["ports"].keys()),"fixture input exposed")
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
                metrics=dict(ff=sum(layout["clocks"].values()),cells=len(m["cells"]),area=area)
                row=dict(variant=name,reverse=reverse,cost=metrics,layout=layout,script=script,net=sha(d/"mounted.v"))
                print(name,reverse,metrics,layout["clocks"],flush=True)
                if name!="prior":
                    execute(d,"iverilog","-g2012","-s","light_trial",f"-Plight_trial.KIND={kind}","-o","mapped",
                            "models.v","mounted.v","trial.sv")
                    output=execute(d,"vvp","mapped",timeout=118)
                    need(stream(output)==expected,("bus",name,reverse))
                    row["trace"]=expected;row["stats"]=sim.check(output,name,items)[0]
                    print("PASS",expected[2],"noninitial bus readings",len(items),"endings",flush=True)
                results.append(row)
    save(out/"cost.json",dict(inputs=versions,abc=abc,library=lib,rows=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"trials")
