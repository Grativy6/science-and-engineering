"""Check full mapped circuits and helper fanout. IPC and memories are out of scope."""
from writer_root import HERE,ROOT,setup,execute,sha,need,pins,save
from writer_run import NAMES,vectors,cases
from stamp_price import reach
from collections import Counter,defaultdict
from pathlib import Path
import re,tempfile,json,sys,hashlib
def fanout(m,ports):
    # A structural overapproximation. Include every input -> output edge
    # in a library cell, including paths across flip-flops in later cycles.
    graph=defaultdict(set)
    for cell in m["cells"].values():
        io=cell["port_directions"]
        all_out=set(b for p,bs in cell["connections"].items() if io[p]=="output" for b in bs)
        for p,bs in cell["connections"].items():
            if io[p]=="input":
                for b in bs:graph[b].update(all_out)
    all_ports=m["ports"];reports={}
    for name in ports:
        seen=set();todo=list(all_ports[name]["bits"])
        while todo:
            b=todo.pop()
            if b in seen:continue
            seen.add(b);todo.extend(graph[b])
        reports[name]=sorted(n for n,w in all_ports.items() if w["direction"]=="output" and seen.intersection(w["bits"]))
    return reports
def transcript(s):
    return "\n".join(l for l in s.splitlines() if l.startswith(("begin ","result ","pin ","PASS ")))
def signature(s):return hashlib.sha256(transcript(s).encode()).hexdigest()
def build(d,out,files,top,mode,rev,archive):
    key=top+str(mode)+("B" if rev else "A")
    part=f"chparam -set CONTROL {mode} writer_port" if top=="writer_port" else ""
    ys=f"""read_verilog -sv {' '.join(files)}
{part}
synth -top {top} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    report=execute(d,"yosys","-Q","-T","-p",ys)
    m=json.loads((d/"mapped.json").read_bytes())["modules"][top]
    parts=Counter(c["type"] for c in m["cells"].values())
    cost=dict(cells=sum(parts.values()),ff=sum(v for k,v in parts.items() if k.startswith("DFF")),
              area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",report)[1]))
    cones=reach(m)
    result=dict(top=top,mode=mode,reversed=rev,cost=cost,connections=cones,script=ys,gate_pin=sha(d/"gates.v"))
    print(key,cost,flush=True)
    if top=="writer_port":
        reachable=fanout(m,("helper","draft_a","draft_b","splice","helper_piece","back","suggestion","token_id","recipient"))
        for name in ("helper","draft_a","draft_b"):need(reachable[name]==["draft"],reachable)
        for name in ("back","suggestion"):need(not reachable[name],reachable)
        for name in ("splice","helper_piece"):
            if mode==1:need("effects" in reachable[name],reachable)
            else:need(not reachable[name],reachable)
        need("effects" in reachable["token_id"],"dead writer")
        result["fanout"]=reachable
        print("reset paths from writer inputs",{n:v for n,v in cones["resets"].items() if n in
            ("token_id","token_valid","turn","halted","trap","helper_piece","button","recipient","seen","sample_ok")},flush=True)
        script=(HERE/"writer_test.sv").read_text().replace("writer_port #(.CONTROL(CONTROL)) dut","writer_port dut")
        (d/"fixture.sv").write_text(script)
        execute(d,"iverilog","-g2012","-s","writer_test",f"-Pwriter_test.CONTROL={mode}","-o","sim","models.v","gates.v","fixture.sv")
        s=execute(d,"vvp","sim",timeout=75)
        raw=(archive/(NAMES[mode]+".txt")).read_text()
        if transcript(raw)!=transcript(s):
            diff=[(i,x,y) for i,(x,y) in enumerate(zip(transcript(raw).splitlines(),transcript(s).splitlines())) if x!=y]
            (out/(key+"-diff.txt")).write_text("\n".join(f"{i}\nRTL {x}\nNET {y}" for i,x,y in diff[:14]))
            need(False,(key,len(diff)))
        result["transcript"]=signature(s)
        print("exact replay",flush=True)
    return result
def main(out,archive):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="resident-map-") as wd:
        d=Path(wd);files=setup(d);(d/"writer.txt").write_text(vectors(list(cases())))
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        rows=[]
        for rev in (False,True):
            for top,mode in (("question_frame",0),("writer_port",0),("writer_port",1)):
                rows.append(build(d,out,files[::-1] if rev else files,top,mode,rev,archive))
        save(out/"size.json",dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
             models=sha(d/"models.v"),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"paths")
