"""Map the two final protection strategies. Trace clock pins and check mapped outputs."""
from edge_root import *
import lamp_root,lamp_events,lamp_run,edge_run,ink_size
from post_run import digest
from writer_price import fanout
from collections import Counter,defaultdict
import json
REF=lamp_root.ROOT
def mounted(which):
    # Same private contract as installed_ink. Hide internal new probes.
    s=ink_size.wrapper()
    if which=="island":
        s=change(s,"input wire clk,","input wire clk,reader_step,ref_ok,")
        s=change(s,"ink_top #(.W(W)) reader(","edge_reader #(.W(W)) reader(.cost(),.credit(),.expiry(),.lamp(effects),.effects(),.vote(),.remaining(),")
    elif which=="dual":
        s=change(s,"input wire clk,","input wire clk,ref_clk,ref_ok,")
        s=change(s,"ink_top #(.W(W)) reader(","supervised_ink #(.W(W)) reader(.cost(),.credit(),.expiry(),.visible(effects),.effects(),.window_live(),.captured(),.expired(),")
    else:s=change(s,"ink_top #(.W(W)) reader(","timed_ink #(.W(W)) reader(.cost(),.credit(),.expiry(),")
    return s
def fixture(which):
    island=which=="island"
    s=edge_run.fixture() if island else lamp_events.fixture()
    line=next(l for l in s.splitlines() if " dut(" in l)
    stub="""    wire [2:0] private_status=0;
    assign ticket=0;assign phase=0;assign effects=visible;
    installed_ink mounted_gate(.effects(visible),.*);"""
    stub+= "\n    assign remaining=0;assign vote=reader_step && confirm;" if island else "\n    assign expired=0;assign captured=0;assign window_live=0;"
    return change(s,line,stub)
def audit(net):
    # The only way into the lamp in the island must be the Q pin of a
    # single clocked cell per addressed output. Independent of technology
    # pin names except for the already pinned library.
    ports=net["ports"];cells=net["cells"]
    domain={ports[p]["bits"][0]:p for p in ("clk","ref_clk") if p in ports}
    incoming={};regs={};sources={};direct={}
    for k,v in ports.items():
        if v["direction"]=="input":
            for b in v["bits"]:sources[b]=k
    for ident,c in cells.items():
        n=c["connections"];io=c["port_directions"]
        outputs=[t for key,bits in n.items() if io[key]=="output" for t in bits]
        if c["type"].startswith("DFF"):
            need(len(n["CK"])==1 and n["CK"][0] in domain,(ident,n["CK"]))
            side=domain[n["CK"][0]]
            regs[ident]=side
            for b in outputs:direct[b]=ident
        else:
            need(not c["type"].startswith(("$","LAT")),c["type"])
            ins=[t for key,bits in n.items() if io[key]=="input" for t in bits]
            for b in outputs:incoming[b]=ins
    def roots(bit):
        seq=set();pins=set();todo=[bit];seen=set()
        while todo:
            b=todo.pop()
            if b in seen:continue
            seen.add(b)
            if b in direct:seq.add(direct[b])
            elif b in sources:pins.add(sources[b])
            else:todo.extend(incoming.get(b,[]))
        return seq,pins
    crossings=Counter();clears=Counter()
    for cell,clock in regs.items():
        for kind,bits in cells[cell]["connections"].items():
            if kind not in ("RN","SN","D"):continue
            q,portsrc=roots(bits[0])
            for v in q:
                if regs[v]!=clock:crossings[regs[v]+" to "+clock+" "+kind]+=1
            if kind!="D":clears.update(portsrc)
    lamps=[]
    for route in (0,3):
        b=ports["effects"]["bits"][route]
        q,portsrc=roots(b)
        lamps.append(dict(route=route,direct=b in direct,flops=len(q),clock=sorted(set(regs[v] for v in q)),external=sorted(portsrc)))
    return dict(domains=dict(Counter(regs.values())),crossings=dict(crossings),clear_paths=dict(clears),lamps=lamps)
def project(s):
    settled=[];transitions=[]
    for line in s.splitlines():
        f=line.split()
        if not f or f[0] not in ("end","obs"):continue
        a=list(map(int,f[1:]))
        if f[0]=="end":
            # trial length, vote, ref count, physical bank, lamp count,
            # samples high and first start. Raw and debug pins stay internal.
            settled.append(a[:5]+a[6:9]);transitions.append(a[9+1:12])
        else:settled.append(a[:7]+a[8:10])
    return settled,transitions
def gate_test(d,out,which,rev,source):
    island=which=="island"
    data=edge_run.schedules() if island else lamp_events.inputs()
    name="island" if island else "gate"
    top="edge_trial" if island else "lamp_trial"
    (d/"fixture.sv").write_text(fixture(which));(d/"commands.txt").write_text(lamp_events.vectors(data))
    execute(d,"iverilog","-g2012","-s",top,"-o","test","models.v","net.v","fixture.sv")
    mapped=execute(d,"vvp","test",timeout=86)
    log=text(source/(name+".txt"))
    a,p=project(log);b,q=project(mapped)
    key=which+"-"+str(int(rev))
    if a!=b:
        diff=[(i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]
        (out/(key+"-difference.txt")).write_text("\n".join(map(str,diff[:20])))
        need(False,(key,len(diff)))
    need(len(q)==len(data) and "PASS 0 0" in mapped,"gate coverage")
    # Count all transitions, including events absent from settled samples.
    raw=[list(map(int,l.split()[1:])) for l in mapped.splitlines() if l.startswith("end ")]
    unexpected=[v for v in raw if v[6]!=v[10]]
    (out/(key+"-edges.txt")).write_text("".join(" ".join(map(str,v))+"\n" for v in unexpected))
    if island:need(not unexpected and q==p,"phantom start")
    print("PASS",key,len(b),"observations,",len(unexpected),"excess-transition histories",flush=True)
    return dict(visible=digest(json.dumps(a)),pins=len(a),attempts=len(p),glitches=len(unexpected),
                transitions=digest(json.dumps(q)),rtl_transition_match=p==q)
def map_one(d,out,files,which,rev,sources):
    program=f"""read_verilog -sv {' '.join(files[::-1] if rev else files)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json net.json
write_verilog -noattr net.v"""
    log=execute(d,"yosys","-Q","-T","-p",program)
    m=json.loads((d/"net.json").read_bytes())["modules"]["installed_ink"]
    boundary=audit(m)
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    count=dict(cells=len(m["cells"]),ff=sum(boundary["domains"].values()),area=area)
    print(which,rev,count,boundary["crossings"],boundary["lamps"],flush=True)
    support=["draft_a","draft_b","helper","relay","suggestion","back"]
    if which!="base":support+=["ref_ok"]
    if which=="dual":support+=["ref_clk"]
    links=fanout(m,support)
    need(all(links[n]==["draft"] for n in ("draft_a","draft_b","helper")),"helper")
    need(not any(links[n] for n in ("relay","suggestion","back")),"input")
    if which!="base":need(links["ref_ok"]==["effects"],("authority",links))
    if which=="dual":need(links["ref_clk"]==["effects"],"veto clock")
    if which=="island":
        need(not boundary["crossings"] and all(a["direct"] and a["flops"]==1 and a["clock"]==["clk"] for a in boundary["lamps"]),"lamp path")
        need("reader_step" not in boundary["clear_paths"],"enable on clear")
    rec=dict(which=which,rev=rev,count=count,report=boundary,links=links,script=program,net=sha(d/"net.v"))
    if which!="base":rec["test"]=gate_test(d,out,which,rev,sources[which])
    return rec
def main(out,primary,first):
    out.mkdir();records=[];sigs={}
    for which in ("base","dual","island"):
        with tempfile.TemporaryDirectory(prefix="pulse-area-") as wd:
            d=Path(wd);prepare(d,[])
            files={"base":ceiling_root.assemble,"dual":lamp_root.assemble,"island":assemble}[which](d)+["visible.sv"]
            (d/"visible.sv").write_text(mounted(which))
            sigs[which]=pins(d,files)
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            for rev in (False,True):records.append(map_one(d,out,files,which,rev,{"dual":first,"island":primary}))
            binary=sha(d/"usr/bin/berkeley-abc");lib=sha(d/"cells.lib")
    save(out/"cost.json",dict(versions=sigs,abc=binary,lib=lib,rows=records))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"events",Path(sys.argv[3]).resolve() if len(sys.argv)>3 else REF/"trials")
