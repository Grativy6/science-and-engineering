"""Map the same installed port with and without the owner-side observation."""
from click_root import *
from press_price import top as prior
from click_run import cases,fixture,vectors,score
from writer_price import fanout
import json,re
from collections import Counter
SET=("base","first","slower","poll")
def top(name):
    s=prior()
    if name=="base":return s
    kind,n=MODES[name]
    s=change(s,"    output wire [W-1:0] program_bit,","""    output wire [5:0] card,output wire recorded,valid_then,matched,duplicate,
    output wire [W-1:0] program_bit,""")
    return change(s,"edge_reader #(.W(W)) reader(",f"click_reader #(.W(W),.KIND({kind}),.STAGES({n})) reader(.may_program(),")
def bench():
    return change(fixture(),"    click_reader #(.KIND(KIND),.STAGES(STAGES)) dut(.*);","""    installed_ink dut(.*);
    assign lamp=effects;
    assign vote=confirm;
    assign phase=0;
    assign remaining=0;
    assign may_program=matched && valid_then && !duplicate && card==show && (card==1 || card==8);""")
def projection(raw):
    selected=[]
    for line in raw.splitlines():
        z=line.split()
        if not z:continue
        if z[0]=="end":selected.append(line)
        elif z[0]=="obs":
            # Drop the private state number and outlet countdown.
            selected.append(" ".join(z[:18]+[z[19]]))
    return "\n".join(selected)
def structure(net):
    pins=net["ports"];cells=net["cells"]
    dom={pins[k]["bits"][0]:k for k in ("clk","button")}
    names={};counts=Counter();paths={}
    for k,c in cells.items():
        if c["type"].startswith("DFF"):
            pin=c["connections"]["CK"][0]
            need(pin in dom,"unrecognized clock")
            counts[dom[pin]]+=1
            for b in c["connections"]["Q"]:names[b]=dom[pin]
        else:need(not c["type"].startswith(("$","LAT")),"unmapped cell")
    lamps=[names.get(pins["effects"]["bits"][i]) for i in (0,3)]
    need(lamps==["clk","clk"],"registered outputs")
    wanted=["helper","draft_a","draft_b","suggestion","relay","back"]
    paths=fanout(net,wanted)
    for k in wanted:need(paths[k]==(["draft"] if k in wanted[:3] else []),(k,paths[k]))
    return dict(clocks=dict(counts),lamp=lamps,helper=paths)
def main(out,source):
    out.mkdir();prices=[];versions={}
    items=list(cases());stim=vectors(items)
    with tempfile.TemporaryDirectory(prefix="capture-price-") as wd:
        d=Path(wd);prepare(d,[]);fs=assemble(d)+["mounted.sv"]
        (d/"test.sv").write_text(bench());(d/"events.txt").write_text(stim)
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        for name in SET:
            (d/"mounted.sv").write_text(top(name))
            versions[name]=pins(d,fs+["events.txt","test.sv"])
            for rev in (False,True):
                ys=f"""read_verilog -sv {' '.join(fs[::-1] if rev else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json net.json
write_verilog -noattr net.v"""
                msg=execute(d,"yosys","-Q","-T","-p",ys)
                m=json.loads((d/"net.json").read_bytes())["modules"]["installed_ink"]
                conn=structure(m)
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",msg)[1])
                price=dict(ff=sum(conn["clocks"].values()),cells=len(m["cells"]),area=area)
                print(name,int(rev),price,conn["clocks"],flush=True)
                record=dict(variant=name,reverse=rev,cost=price,layout=conn,net=sha(d/"net.v"),script=ys)
                if name!="base":
                    ref=projection(text(source/(name+".txt")))
                    k,n=MODES[name]
                    execute(d,"iverilog","-g2012","-s","click_trial",f"-Pclick_trial.KIND={k}",f"-Pclick_trial.STAGES={n}","-o","sim","models.v","net.v","test.sv")
                    raw=execute(d,"vvp","sim",timeout=90)
                    got=projection(raw)
                    if ref!=got:
                        first=next(((j,a,b) for j,(a,b) in enumerate(zip(ref.splitlines(),got.splitlines())) if a!=b),None)
                        need(False,("unequal trace",name,first))
                    stats,_=score(raw,name,items)
                    record["trace"]=digest(got);record["stats"]=stats
                    print("PASS",name,len(items),"histories and",stats["observations"],"panel samples",flush=True)
                prices.append(record)
        save(out/"results.json",dict(inputs=versions,rows=prices,lib=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc")))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"trial")
