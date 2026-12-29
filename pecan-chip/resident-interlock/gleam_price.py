"""Price the lamp and its readback interface. Verify raw electrical transitions as well as settled bus samples."""
from gleam_root import *
from pilot_price import fanout
from atlamp_price import top as previous
import gleam_run as sim,json,re
from collections import Counter
def top():
    s=change(previous(0),"    input wire local_ok,",PORTS+"    input wire local_ok,")
    return change(s,"atlamp_reader #","gleam_top #")
def stream(s):
    rows=[l for l in s.splitlines() if l.startswith(("view ","end ","line ","contact ","light ","outlet ","mail ","face ","saw "))]
    status=[l[4:] for l in s.splitlines() if l.startswith("bus ")]
    need(not any("x" in v or "z" in v for v in status),"unknown pins")
    return [digest("\n".join(rows)),digest("\n".join(status)),len(status)]
def connections(net):
    ports=net["ports"];clocks={ports[n]["bits"][0]:n for n in ("clk","button","rx_beat","tx_beat")}
    for i in (0,1):
        clocks[ports["eye"]["bits"][i]]="eye"+str(i)
        clocks[ports["effects"]["bits"][i*3]]="driver"+str(i)
    for cell in net["cells"].values():
        if cell["type"].startswith("INV"):
            inp=cell["connections"]["A"][0]
            if inp in clocks:
                clocks[cell["connections"]["ZN"][0]]="inverted "+clocks[inp]
    hits=Counter();state={};drivers={}
    for cell in net["cells"].values():
        io=cell["connections"]
        for pin,direction in cell["port_directions"].items():
            if direction=="output":
                for b in io[pin]:drivers[b]=cell["type"]
        if cell["type"].startswith("DFF"):
            ck=clocks[io["CK"][0]];hits[ck]+=1
            for q in io["Q"]:state[q]=ck
        else:need(not cell["type"].startswith(("$","LAT")),"unmapped")
    ends=[ports["effects"]["bits"][i] for i in (0,3)]
    regs=[state.get(q) for q in ends]
    need(regs==["clk","clk"],("driver",regs))
    paths=fanout(net,("wire_in","drive_tap","pickup","helper","draft_a","draft_b",
                      "suggestion","back","relay","local_ok","eye","incoming","payload","returned_ack","reply_flip","observer_ok"))
    need(all(paths[v]==["draft"] for v in ("helper","draft_a","draft_b")),"helper")
    need(not any(paths[v] for v in ("suggestion","back","relay")),"untrusted")
    outputs={"word","ready_mail","got","mail_error","confirmed","flip","record"}
    for key in ("eye","incoming","payload","returned_ack","reply_flip","observer_ok"):
        need(paths[key] and set(paths[key])<=outputs,(key,paths[key]))
    need(set(paths["local_ok"])-outputs=={"effects","gate_ok"},paths["local_ok"])
    for v in ("drive_tap","pickup"):need(set(paths[v])=={"send","wire_out"},"sensor")
    need({"effects","lamp_request","program_bit"}<=set(paths["wire_in"]),"receiver")
    return dict(clocks=dict(hits),links=paths,drivers=[drivers[q] for q in ends],registered=regs)
def bench():
    x=change(sim.fixture(),"    gleam_top #(.CUT(KIND)) dut(.pending(pending_check),.*);","""    installed_ink dut(.*);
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
                      wire_out,wire_in,scan_phase,alarm,frame_ok,returned,advance,qualified,waiting,kept,fresh,local_ok,gate_ok,lamp_request,ready_mail,word,got,record,confirmed,mail_error,flip});''')
def main(out,source):
    out.mkdir();items=list(sim.cases());v=sim.vectors(items)
    results=[];versions={}
    with tempfile.TemporaryDirectory(prefix="gleam-logic-") as wd:
        d=Path(wd);prepare(d,[])
        fs=assemble(d)+["txrx.sv"]
        (d/"events.txt").write_text(v);(d/"bench.sv").write_text(bench())
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        n="output"
        (d/"txrx.sv").write_text(top());versions[n]=pins(d,fs+["events.txt","bench.sv"])
        cmd=["iverilog","-g2012","-s","gleam_trial"]
        execute(d,*cmd,"-o","rtl",*fs,"bench.sv")
        original=execute(d,"vvp","rtl",timeout=130)
        reference=stream(original)
        need(reference[0]==stream(text(source/(n+".txt")))[0] and
              reference[2]==sum(len(seq)-1 for _,seq in items),"visibility")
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
            info=connections(net)
            need(not set(net["ports"]).intersection(("force_mask","force_value","freeze","speed","pair_in")),"test fixture")
            need(len(set(net["ports"]["wire_out"]["bits"]))==2,"two outputs")
            price=dict(ff=sum(info["clocks"].values()),cells=len(net["cells"]),
              area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",s)[1]))
            print(n,int(reverse),price,info["clocks"],flush=True)
            # The following extra sender exists only in the wire fixture.
            execute(d,*cmd,"-o","sim","models.v","mapped.v","rails_link.sv","bench.sv")
            log=execute(d,"vvp","sim",timeout=148)
            if stream(log)!=reference:
                diffs=[(a,b) for a,b in zip(original.splitlines(),log.splitlines()) if a!=b]
                (out/f"{n}-{int(reverse)}-difference.txt").write_text(str(diffs[:6]))
                need(False,("comparison",len(diffs),diffs[:1]))
            result=sim.parse(log,items)[0]
            results.append(dict(name=n,reverse=reverse,price=price,structure=info,
                 trace=reference,counts=result,script=script,net=sha(d/"mapped.v")))
            print("PASS",reference[2],"bus samples and",len(items),"verdicts",flush=True)
        save(out/"cost.json",dict(inputs=versions,rows=results,abc=sha(d/"usr/bin/berkeley-abc"),lib=sha(d/"cells.lib")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"trials")
