"""Measure the actual blink port and count sampled stages along every contact path."""
from pathlib import Path
from collections import defaultdict,Counter,deque
from bell_root import *
from echo_build import prepare
from bell_cases import vectors,programs,bench,OUTPUTS
from post_price import normalization
from post_run import digest
from stamp_price import reach
from writer_price import fanout
import re,sys,json
HIDDEN=("ticket","resident","listening","notice","launch","wants","send_cue","flow","phase","stage","situation","proposal")
def external():
    s=text(HERE/"bell.sv")
    start=s.index("module local_bell #")
    head=s[start:s.index(");",start)+2]
    for old,new in (
        ("module local_bell #","module installed_bell #"),
        ("assigned,ticket","assigned"),
        ("draft,resident","draft"),
        ("effects,proposal,show","effects,show"),
        ("event_out,stage,phase,situation,flow,\n    output wire listening,notice,launch,wants,send_cue","event_out")):
        head=change(head,old,new)
    return head+"\n    local_bell #(.MODE(MODE)) system_under_test("+",".join("."+n+"()" for n in HIDDEN)+",.*);\nendmodule\n"
def paths(net,signal):
    """Cheapest path in flip-flops with complete connectivity inside each cell."""
    graph=defaultdict(list);ports=net["ports"]
    for c in net["cells"].values():
        io=c["port_directions"];data=c["connections"]
        outputs=[bit for k,bits in data.items() if io[k]=="output" for bit in bits]
        seq=int(c["type"].startswith("DFF"))
        for k,bits in data.items():
            if io[k]!="input":continue
            for bit in bits:
                graph[bit].extend((out,seq if k=="D" else 0) for out in outputs)
    costs={b:0 for b in ports[signal]["bits"]};q=deque(costs)
    while q:
        b=q.popleft()
        for dest,delta in graph[b]:
            v=costs[b]+delta
            if costs.get(dest,999)>v:
                costs[dest]=v;q.append(dest) if delta else q.appendleft(dest)
    return {n:min(costs[b] for b in p["bits"] if b in costs) for n,p in ports.items()
            if p["direction"]=="output" and any(b in costs for b in p["bits"])}
def projection(log):
    data=[]
    for line in log.splitlines():
        z=line.split()
        if not z:continue
        if z[0]=="pin":
            mask=0
            for n,w in OUTPUTS:mask=(mask<<w)+(0 if n in HIDDEN or n=="during_stop" else (1<<w)-1)
            data.append(f"{z[1]} {z[2]} {int(z[3],16)&mask:x}")
        if z[0]=="end":
            data.append(" ".join(z[1:2]+z[5:]))
        if z[0]=="PASS":data.append(line)
    return "\n".join(data)
def gatebench():
    body=change(bench(),"local_bell #(.MODE(MODE)) dut(.*);","installed_bell dut(.*);")
    body=change(body,"    reg [1:0] held;","".join(f"    assign {n}=0;\n" for n in HIDDEN)+"    reg [1:0] held;")
    body=change(body,"seen!=proposal","seen!=show")
    return body
def build(d,out,files,top,m,rev,archive):
    model=top in ("local_bell","installed_bell")
    param="MODE" if model else "KIND"
    ys=f"""read_verilog -sv {' '.join(files[::-1] if rev else files)}
chparam -set {param} {m} {top}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json net.json
write_verilog -noattr net.v"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    net=json.loads((d/"net.json").read_bytes())["modules"][top]
    kinds=Counter(c["type"] for c in net["cells"].values())
    need(not any(x.startswith("$") for x in kinds),"unmapped")
    ff=sum(n for k,n in kinds.items() if k.startswith("DFF"))
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    label=f"{top}-{m}-{int(rev)}"
    print(label,ff,sum(kinds.values()),area,flush=True)
    meta=dict(top=top,mode=m,rev=rev,ff=ff,cells=sum(kinds.values()),area=area,script=ys,gate=sha(d/"net.v"))
    if model:
        links=fanout(net,("helper","draft_a","draft_b","relay","contact","u","v","back","suggestion"))
        delay=paths(net,"contact")
        reset=reach(net)["resets"]
        need(not set(reset).intersection(("u","v","helper","contact","relay","turn","journal","arm_key","button","seen","sample_ok")),reset)
        if m in (0,1,2):
            need(all(links[k]==["draft"] for k in ("helper","draft_a","draft_b")) and
                 not any(links[k] for k in ("relay","back","suggestion")),links)
            need(all("effects" in links[k] for k in ("u","v","contact")),links)
            need(min(delay.values())>=2 and delay["effects"]>=2,delay)
            if top=="local_bell":need(delay["notice"]==2,delay)
        if m==3:need(not links["contact"] and "effects" in links["relay"],links)
        if m==5:need("effects" in links["helper"],links)
        meta.update(paths=links,sample_stages=delay,resets=reset)
        if top=="installed_bell" and m in (0,1,2) and (not rev or m==0):
            (d/"gatebench.sv").write_text(gatebench())
            execute(d,"iverilog","-g2012","-s","bell_test",f"-Pbell_test.MODE={m}","-o","sim","models.v","net.v","gatebench.sv")
            actual=projection(execute(d,"vvp","sim",timeout=100))
            baseline=projection(text(archive/(NAMES[m]+".txt")))
            if actual!=baseline:
                diff=[f"{i} {a}\n{b}" for i,(a,b) in enumerate(zip(baseline.splitlines(),actual.splitlines())) if a!=b]
                (out/(label+".txt")).write_text("\n".join(diff[:12]))
                need(False,(label,len(diff)))
            meta["transcript"]=digest(actual)
            print("PASS projected replay",label,flush=True)
    return meta
def main(out,archive):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="bell-price-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["external.sv"]
        (d/"external.sv").write_text(external())
        (d/"drive.txt").write_text(vectors(list(programs())))
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        rows=[]
        for rev in (False,True):
            for top,ms in (("bell_score",(0,1)),("bell_sampler",(0,1,2)),("local_bell",(0,1)),
                           ("installed_bell",(0,1,2) if rev else (0,1,2,3,5))):
                for mode in ms:rows.append(build(d,out,files,top,mode,rev,archive))
        save(out/"size.json",dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
            bench=digest(gatebench()),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"sample")
