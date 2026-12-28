"""Map both ends without shorting the modeled wire. Check the two clock domains and the original lamp."""
from pilot_root import *
from writer_price import fanout
from collections import Counter
import pilot_run as sim,gap_price,json,re

def top(k):
    s=gap_price.top("panel")
    s=change(s,"    input wire panel_supply,reference_b,returned,",PORTS+"\n    input wire panel_supply,reference_b,")
    return change(s,"gap_reader #(.W(W),.MODE(0))",f"pilot_reader #(.W(W),.STYLE({k}))")
def bench():
    x=change(sim.fixture(),"    pilot_reader #(.STYLE(KIND)) dut(.pending(pending_check),.*);","""    installed_ink dut(.*);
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
                      show,event_out,program_bit,lamp,settled,pending_check,send,commission,
                      wire_out,wire_in,scan_phase,alarm,frame_ok,returned});''')
def stream(s):
    rows=[l for l in s.splitlines() if l.startswith(("view ","end ","line "))]
    status=[l[4:] for l in s.splitlines() if l.startswith("bus ")]
    need(not any("x" in v or "z" in v for v in status),"unknown pin")
    return [digest("\n".join(rows)),digest("\n".join(status)),len(status)]
def connections(net,k):
    ports=net["ports"];clocks={ports[n]["bits"][0]:n for n in ("clk","button","rx_beat","tx_beat")}
    state={};hits=Counter();loaded=set()
    for cell in net["cells"].values():
        pins=cell["connections"]
        if cell["type"].startswith("DFF"):
            clk=clocks[pins["CK"][0]]
            hits[clk]+=1
            for q in pins["Q"]:state[q]=clk
        else:need(not cell["type"].startswith(("$","LAT")),"unmapped")
        for p,direction in cell["port_directions"].items():
            if direction=="input":loaded.update(pins[p])
    need(all(state.get(ports["effects"]["bits"][i])=="clk" for i in (0,3)),"unregistered light")
    need(not ({"jam","pin","prewire","lagged","delay","wire_open","face"}&ports.keys()),"test input")
    active=[int(b in loaded) for b in ports["wire_in"]["bits"]]
    need(active==[1,int(k==3)],"unexpected receive pins")
    if k!=3:need(ports["wire_out"]["bits"][1]=="0","extra transmit pin")
    paths=fanout(net,("wire_in","drive_tap","pickup","helper","draft_a","draft_b","suggestion","back","relay"))
    need(all(paths[v]==["draft"] for v in ("helper","draft_a","draft_b")),"helper")
    need(not any(paths[v] for v in ("suggestion","back","relay")),"untrusted")
    for v in ("drive_tap","pickup"):
        need(set(paths[v])=={"send","wire_out"},"direct tap path")
    need("effects" in paths["wire_in"] and "program_bit" in paths["wire_in"],"missing receiver")
    return dict(clocks=dict(hits),links=paths,rx=active)
def main(out,source):
    out.mkdir();items=list(sim.cases());v=sim.vectors(items)
    results=[];versions={}
    with tempfile.TemporaryDirectory(prefix="pilot-logic-") as wd:
        d=Path(wd);prepare(d,[])
        fs=assemble(d)+["txrx.sv"]
        (d/"events.txt").write_text(v);(d/"bench.sv").write_text(bench())
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        for k,n in enumerate(MODES):
            (d/"txrx.sv").write_text(top(k));versions[n]=pins(d,fs+["events.txt","bench.sv"])
            cmd=["iverilog","-g2012","-s","pilot_trial",f"-Ppilot_trial.KIND={k}"]
            execute(d,*cmd,"-o","rtl",*fs,"bench.sv")
            original=execute(d,"vvp","rtl",timeout=130)
            reference=stream(original)
            need(reference[0]==stream(text(source/(n+".txt")))[0] and
                  reference[2]==sum(len(seq)-1 for _,seq,_ in items),"visibility")
            for reverse in (False,True):
                script=f"""read_verilog -sv {' '.join(fs[::-1] if reverse else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json cells.json
write_verilog -noattr mapped.v"""
                s=execute(d,"yosys","-Q","-T","-p",script)
                net=json.loads((d/"cells.json").read_bytes())["modules"]["installed_ink"]
                info=connections(net,k)
                price=dict(ff=sum(info["clocks"].values()),cells=len(net["cells"]),
                  area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",s)[1]))
                print(n,int(reverse),price,info["clocks"],flush=True)
                # The following extra sender exists only in the wire fixture.
                execute(d,*cmd,"-o","sim","models.v","mapped.v","pilot_link.sv","bench.sv")
                log=execute(d,"vvp","sim",timeout=148)
                if stream(log)!=reference:
                    diffs=[(a,b) for a,b in zip(original.splitlines(),log.splitlines()) if a!=b]
                    (out/f"{n}-{int(reverse)}-difference.txt").write_text(str(diffs[:6]))
                    need(False,("comparison",len(diffs),diffs[:1]))
                result=sim.parse(log,items,n)[0]
                results.append(dict(name=n,reverse=reverse,price=price,structure=info,
                     trace=reference,counts=result,script=script,net=sha(d/"mapped.v")))
                print("PASS",reference[2],"bus samples and",len(items),"verdicts",flush=True)
        save(out/"cost.json",dict(inputs=versions,rows=results,abc=sha(d/"usr/bin/berkeley-abc"),lib=sha(d/"cells.lib")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"runs")
