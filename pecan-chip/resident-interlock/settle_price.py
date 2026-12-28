"""Price the installed qualification gate. Debug states do not leave the chip."""
from settle_root import *
import click_price,light_price,settle_run as sim,re,json
SET=("base","guard","before","poll","expire")
def top(name):
    body=light_price.top("all")
    if name=="base":return body
    body=change(body,"    output wire [W-1:0] program_bit,",
        "    output wire settled,pending_check,\n    output wire [W-1:0] program_bit,")
    return change(body,"light_reader #(.W(W),.KIND(0)) reader(",
          f"settled_reader #(.W(W),.KIND({MODES.index(name)})) reader(.pending(pending_check),.agree(),.at_press(),.deliver(),")
def trial():
    s=change(sim.fixture(),"    settled_reader #(.KIND(KIND)) dut(.pending(pending_check),.*);","""    installed_ink dut(.*);
    assign lamp=effects;
    assign vote=confirm;
    assign phase=0;
    assign remaining=0;
    assign may_program=0;
    assign at_press=0;
    assign deliver=0;
    assign agree=0;""")
    return change(s,'                    if(duplicate && KIND==0 && may_program)$fatal(1,"duplicate");',
       '''                    if(idx>0)$display("bus %h",{recorded,known,unanimous,matched,duplicate,card,reports,
                    quality,separate,assigned,can_assign,draft,ready,closed,load_write,bound,confirm,
                    show,event_out,program_bit,lamp,settled,pending_check});''')
def stream(log):
    readings=[];bus=[]
    for l in log.splitlines():
        if l.startswith("end "):readings.append(l)
        if l.startswith("view "):
            fields=l.split()
            readings.append(" ".join(x for i,x in enumerate(fields) if i not in (11,14,16)))
        if l.startswith("guard "):
            f=l.split();readings.append(" ".join(f[:4]+[f[5]]))
        if l.startswith("bus "):bus.append(l[4:])
    need(not any("x" in x or "z" in x for x in bus),"undefined result")
    return [digest("\n".join(readings)),digest("\n".join(bus)),len(bus)]
def main(out,source):
    out.mkdir();rows=[];versions={}
    cases=list(sim.cases());v=sim.vectors(cases)
    for name in SET:
        with tempfile.TemporaryDirectory(prefix="settle-asic-") as td:
            d=Path(td);prepare(d,[])
            fs=(light_root.assemble(d) if name=="base" else assemble(d))+["mounted.sv"]
            (d/"mounted.sv").write_text(top(name));files=fs.copy()
            if name!="base":
                k=MODES.index(name)
                (d/"trial.sv").write_text(trial());(d/"events.txt").write_text(v)
                files+=["trial.sv","events.txt"]
                cmd=["iverilog","-g2012","-s","settle_trial",f"-Psettle_trial.KIND={k}"]
                execute(d,*cmd,"-o","rtl",*fs,"trial.sv")
                raw=execute(d,"vvp","rtl",timeout=115)
                expected=stream(raw)
                need(expected[0]==stream(text(source/(name+".txt")))[0] and
                    expected[2]==sum(len(s)-1 for _,s,_ in cases),"port projection")
            versions[name]=pins(d,files)
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            lib=sha(d/"cells.lib");abc=sha(d/"usr/bin/berkeley-abc")
            for rev in (False,True):
                script=f"""read_verilog -sv {' '.join(fs[::-1] if rev else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json installed.json
write_verilog -noattr mapped.v"""
                msg=execute(d,"yosys","-Q","-T","-p",script)
                m=json.loads((d/"installed.json").read_bytes())["modules"]["installed_ink"]
                layout=click_price.structure(m)
                need(not ({"face","actual","age","illuminate","delay","extinguish","broken","right_id"}&m["ports"].keys()),"truth exposed")
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",msg)[1])
                counts=dict(cells=len(m["cells"]),area=area,ff=sum(layout["clocks"].values()))
                row=dict(variant=name,rev=rev,cost=counts,ports=layout,net=sha(d/"mapped.v"),script=script)
                print(name,int(rev),counts,layout["clocks"],flush=True)
                if name!="base":
                    execute(d,*cmd,"-o","sim","models.v","mapped.v","trial.sv")
                    s=execute(d,"vvp","sim",timeout=150)
                    if stream(s)!=expected:
                        diff=[(a,b) for a,b in zip(raw.splitlines(),s.splitlines()) if a!=b]
                        (out/f"{name}-{int(rev)}-mismatch.txt").write_text(str(diff[:12]))
                        need(False,(name,len(diff),diff[:2]))
                    row["trace"]=expected
                    print("PASS",expected[2],"pre-edge status readings",len(cases),"endings",flush=True)
                rows.append(row)
    save(out/"cost.json",dict(inputs=versions,abc=abc,lib=lib,rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"inputs")
