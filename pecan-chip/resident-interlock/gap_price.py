"""Same primary port and declaration of both cable endpoints. No test-side answer input."""
from gap_root import *
from writer_price import fanout
import gap_run as sim,settle_price,click_price,re,json
SET=("base","panel","one","live","after")
def top(name):
    s=settle_price.top("guard")
    if name=="base":return s
    s=change(s,"    output wire settled,pending_check,",EXTRA+"\n    output wire settled,pending_check,")
    return change(s,"settled_reader #(.W(W),.KIND(0)) reader(",f"gap_reader #(.W(W),.MODE({MODES.index(name)})) reader(")
def trial():
    x=change(sim.fixture(),"    gap_reader #(.MODE(KIND)) dut(.pending(pending_check),.*);","""    installed_ink dut(.*);
    assign lamp=effects;
    assign vote=confirm;
    assign phase=0;
    assign remaining=0;
    assign may_program=0;
    assign at_press=0;
    assign deliver=0;
    assign agree=0;""")
    return change(x,'                    if(duplicate && KIND==0 && may_program)$fatal(1,"duplicate");',
           '''                    if(idx>0)$display("bus %h",{recorded,known,unanimous,matched,duplicate,card,reports,
                      quality,separate,assigned,can_assign,draft,ready,closed,load_write,bound,confirm,
                      show,event_out,program_bit,lamp,settled,pending_check,send,commission});''')
def stream(log):
    rows=[x for x in log.splitlines() if x.startswith(("end ","line ","view "))]
    bus=[x[4:] for x in log.splitlines() if x.startswith("bus ")]
    need(not any("x" in x or "z" in x for x in bus),"undefined pin")
    return [digest("\n".join(rows)),digest("\n".join(bus)),len(bus)]
def main(out,source):
    out.mkdir();results=[];versions={};items=list(sim.cases());v=sim.vectors(items)
    for name in SET:
        with tempfile.TemporaryDirectory(prefix="panel-asic-") as wd:
            d=Path(wd);prepare(d,[])
            fs=(settle_root.assemble(d) if name=="base" else assemble(d))+["mounted.sv"]
            (d/"mounted.sv").write_text(top(name));files=fs.copy()
            if name!="base":
                k=MODES.index(name);cmd=["iverilog","-g2012","-s","gap_trial",f"-Pgap_trial.KIND={k}"]
                (d/"test.sv").write_text(trial());(d/"events.txt").write_text(v);files+=["test.sv","events.txt"]
                execute(d,*cmd,"-o","rtl",*fs,"test.sv")
                original=execute(d,"vvp","rtl",timeout=117)
                reference=stream(original)
                need(reference[0]==stream(text(source/(name+".txt")))[0] and
                     reference[2]==sum(len(seq)-1 for _,seq,_ in items),"status projection")
            versions[name]=pins(d,files)
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            lib=sha(d/"cells.lib");abc=sha(d/"usr/bin/berkeley-abc")
            for rev in (False,True):
                ys=f"""read_verilog -sv {' '.join(fs[::-1] if rev else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr mapped.v"""
                msg=execute(d,"yosys","-Q","-T","-p",ys)
                m=json.loads((d/"mapped.json").read_bytes())["modules"]["installed_ink"]
                structure=click_price.structure(m)
                need(not ({"face","bad_primary","illuminate","extinguish","wire_open","stale_high","direct_link","delay"}&m["ports"].keys()),"test pins")
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",msg)[1])
                counts=dict(ff=sum(structure["clocks"].values()),cells=len(m["cells"]),area=area)
                row=dict(variant=name,reverse=rev,cost=counts,ports=structure,script=ys,net=sha(d/"mapped.v"))
                print(name,int(rev),counts,structure["clocks"],flush=True)
                if name!="base":
                    reach=fanout(m,("drive_tap","pickup","panel_supply","reference_b","returned"))
                    if name=="panel":
                        need(all(reach[n]==["send"] for n in ("drive_tap","pickup","panel_supply")),"panel port")
                        need(not reach["reference_b"],"hidden reference")
                    need("program_bit" in reach["returned"] and "effects" in reach["returned"],"veto absent")
                    execute(d,*cmd,"-o","sim","models.v","mapped.v","test.sv")
                    raw=execute(d,"vvp","sim",timeout=140)
                    if stream(raw)!=reference:
                        bad=[(a,b) for a,b in zip(original.splitlines(),raw.splitlines()) if a!=b]
                        (out/f"{name}-{int(rev)}-difference.txt").write_text(str(bad[:12]))
                        need(False,(name,len(bad),bad[:1]))
                    row.update(trace=reference,reach=reach,stats=sim.parse(raw,items,name)[0])
                    print("PASS",reference[2],"pre-edge readings",len(items),"endings",flush=True)
                results.append(row)
    save(out/"cost.json",dict(inputs=versions,abc=abc,lib=lib,rows=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"run")
