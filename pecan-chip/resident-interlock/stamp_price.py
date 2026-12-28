"""Audit the actual mapped combinational fan-in of every asynchronous clear."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys,re,tempfile,json
from stamp_root import setup,execute,pins,need,save,sha,change
from stamp_run import CONFIG,encode

def reach(net):
    ports=net["ports"]
    incoming={};controls=[];sinks=[];leaves={}
    for key,v in ports.items():
        if v["direction"]=="input":
            for bit in v["bits"]:leaves[bit]=key
    for cell in net["cells"].values():
        ports2=cell["connections"];io=cell["port_directions"]
        kind=cell["type"]
        if kind.startswith("DFF"):
            for pin in ports2:
                need(pin in ("D","CK","RN","SN","Q","QN"),pin)
                if pin=="D":sinks.extend(ports2[pin])
                if pin in ("RN","SN"):controls.extend(ports2[pin])
                if pin=="CK":need(ports2[pin]==ports["clk"]["bits"],pin)
        else:
            need(not kind.startswith(("$","LAT","SDFF")),kind)
            active=set(b for pin,val in ports2.items() if io[pin]=="input" for b in val)
            for pin,val in ports2.items():
                if io[pin]=="output":
                    for bit in val:incoming[bit]=active
    def trace(netid):
        todo={netid};seen=set()
        while todo:
            bit=todo.pop()
            seen.add(bit)
            todo.update(incoming.get(bit,set())-seen)
        return {leaves[b] for b in seen if b in leaves}
    return dict(resets=dict(sorted(Counter(k for n in controls for k in trace(n)).items())),
                data=dict(sorted(Counter(k for n in sinks for k in trace(n)).items())))
def map_one(d,files,mod,k,m,raw):
    w=4 if m==1 else k+4
    opts=f"-set K {k} -set MODE {m} -set W {w}"
    if mod=="timed_reader":opts+=f" -set RAW {raw}"
    ys=f"""read_verilog -sv {' '.join(files)}
chparam {opts} {mod}
synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json"""
    log=execute(d,"yosys","-Q","-T","-p",ys)
    net=json.loads((d/"mapped.json").read_bytes())["modules"][mod]
    need(len(net["ports"]["sent" if mod=="stamp_tx" else "packet"]["bits"])==w,"cut")
    n=Counter(c["type"] for c in net["cells"].values())
    monitor=reach(net)
    if mod=="timed_reader":
        a=monitor["resets"]
        need((a.get("packet",0)>0)==bool(raw) and "owner_live" in a and "panel_ok" in a,monitor)
        need(not any(p in a for p in ("helper","draft_a","draft_b")) and "packet" in monitor["data"],monitor)
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
    return dict(cells=sum(n.values()),ff=sum(v for key,v in n.items() if key.startswith("DFF")),
                area=area,cones=monitor,script=ys)
def codebook(k):
    n=1<<k
    codes=[[encode(value,t,k,0) for value in (0,1,2,4,3,8,16,32)] for t in range(n)]
    flat=sum(codes,[])
    minimum=min((a^b).bit_count() for a,b in combinations(flat,2))
    need(len(flat)==8*n and minimum==2 and len(flat)==1<<(k+3),k)
    return dict(cards=codes,minimum=minimum,classes=len(flat),bits=1+(len(flat)-1).bit_length())
def main(out):
    with tempfile.TemporaryDirectory(prefix="stamp-area-") as wd:
        d=Path(wd);files=setup(d)
        p=d/"timed_reader.sv"
        body=change(p.read_text(),"output wire sample_ok,","")
        p.write_text(change(body,"wire [5:0] seen;","wire [5:0] seen; wire sample_ok;"))
        costs=[]
        for reverse in (False,True):
            order=files[::-1] if reverse else files
            for name in ("five","six","fold","split","async"):
                k,m,b=CONFIG[name]
                tx,rx=(map_one(d,order,mod,k,m,b) for mod in ("stamp_tx","timed_reader"))
                both={l:round(tx[l]+rx[l],3) for l in ("cells","ff","area")}
                need(tx["ff"]==k and both["ff"]==46+2*k,both)
                costs.append(dict(name=name,reverse=reverse,tx=tx,rx=rx,both=both))
                print(name,reverse,both,"packet to async",rx["cones"]["resets"].get("packet",0),flush=True)
        save(out,dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
            book=[codebook(k) for k in (1,2)],costs=costs))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
