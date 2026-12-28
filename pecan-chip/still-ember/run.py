"""Run from the cached engineering tool wrapper under Linux. No model files."""
from pathlib import Path
from collections import Counter
import json,tempfile,subprocess as sp,hashlib,sys,shutil,re
HOME=Path(__file__).resolve().parent
INPUTS=Path(__import__("os").environ.get("PECAN_TOOLS","."))
def need(x,k):
    if not x:raise ValueError(k)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):
    with p.open("x",encoding="utf8") as f:json.dump(x,f,indent=2);f.write("\n")
def cone(mod,port):
    src={v:k for k,p in mod["ports"].items() if p["direction"]=="input" for v in p["bits"]}
    drivers={}
    for c in mod["cells"].values():
        wires=c["connections"];dirs=c["port_directions"]
        inputs=set(b for k,bits in wires.items() if dirs[k]=="input" for b in bits)
        for k,bits in wires.items():
            if dirs[k]=="output":
                for b in bits:
                    need(b not in drivers,"multiple drivers")
                    drivers[b]=inputs
    seen=set();q=list(mod["ports"][port]["bits"])
    while q:
        x=q.pop()
        if type(x)!=int or x in seen:continue
        seen.add(x)
        if x not in src:q.extend(drivers[x])
    return sorted({src[i] for i in seen if i in src})
def run(out,only=False):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="still-ember-") as td:
        d=Path(td)
        sources=[HOME.parent/"save-my-seat/seat_reader.sv",HOME.parent/"last-pulse/pin_gate.sv",
                 HOME/"ember_port.sv",HOME/"still_ember.sv",HOME/"proof.sv"]
        if not only:sources.append(HOME/"bench.sv")
        for p in sources:shutil.copyfile(p,d/p.name)
        def call(*cmd):
            r=sp.run(cmd,cwd=d,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=180,text=True)
            if r.returncode:raise ValueError(r.stdout[-1500:])
            return r.stdout
        def yosys(code):return call("yosys","-Q","-T","-p",code)
        src="read_verilog -sv seat_reader.sv pin_gate.sv ember_port.sv still_ember.sv\n"
        for file,pin in [("cells.lib","8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"),("logic.deb","647287c7cfe518af90dbfea71316484aa0ca7cdac130450a1a17b9030a118e58")]:
            need(sha(INPUTS/file)==pin,file)
        shutil.copyfile(INPUTS/"cells.lib",d/"cells.lib")
        call("dpkg-deb","-x",INPUTS/"logic.deb",d)
        stats={}
        original="read_verilog -sv seat_reader.sv pin_gate.sv witness_spi.sv last_pulse.sv\n"
        for name in ("witness_spi.sv","last_pulse.sv"):
            shutil.copyfile(HOME.parent/"last-pulse"/name,d/name)
        def estimate(src,mod,style=None,key=None):
            name=mod if style is None else f"style{style}"
            name=key or name
            s=src+("" if style is None else f"chparam -set STYLE {style} still_ember\n")
            log=yosys(s+f"""synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json""")
            cells=json.loads((d/"mapped.json").read_bytes())["modules"][mod]["cells"]
            kinds=Counter(v['type'] for v in cells.values())
            need(not any(k.startswith('$') for k in kinds),kinds)
            stats[name]=dict(cells=sum(kinds.values()),ff=sum(v for k,v in kinds.items() if k.startswith('DFF')),
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]))
            print(name,stats[name],flush=True)
        estimate(original,"pin_gate",key="published")
        for mod in ("pin_gate","resident_compare","home"):estimate(src,mod)
        for style in (0,1,2):estimate(src,"still_ember",style)
        # Check how optimizer choices affect relative counts without changing logic.
        for key,order in [("reverse","read_verilog -sv seat_reader.sv still_ember.sv ember_port.sv pin_gate.sv\n"),("extra",original+"read_verilog -sv ember_port.sv still_ember.sv\n")]:
            estimate(order,"pin_gate",key=key+"_prior")
            for style in (0,1,2):estimate(order,"still_ember",style,key+"_"+str(style))
        yosys(src+"prep -flatten -top home; opt; check -assert; write_json cone.json")
        net=json.loads((d/"cone.json").read_bytes())["modules"]["home"]
        cones={k:cone(net,k) for k in "ready wr wdata blink event_out draft".split()}
        outside={"helper","draft_a","draft_b"}
        need(set(cones["draft"])==outside,"no actual swap")
        for k in set(cones)-{"draft"}:need(not outside.intersection(cones[k]),k)
        need(set("measured_resident approved_load live_load enrolled intent owner_live approve verified_local changed tag durable word_q".split())<=set(cones['blink']),"missing context")
        write(out/"audit.json",dict(source={p.name:sha(p) for p in sources},cones=cones,estimates=stats))
        if not only:
            from paired import desk_pairs
            pairs=desk_pairs()
            need(len(pairs)==4,"prior pairs")
            write(out/"cards.json",pairs)
            (d/"cards.txt").write_text("".join(f"{v['ask']} {v['draft']}\n" for v in pairs.values()))
            call("iverilog","-g2012","-s","test","-o","sim",*[p.name for p in sources])
            trace=call("vvp","sim");need("PASS" in trace,trace)
            (out/"traces.txt").write_text(trace)
            print(trace[-230:],flush=True)
        def sat(name,top,prop,code,opts,should_pass=True):
            cmd=code+"read_verilog -sv proof.sv\nprep -top "+top+" -flatten\nasync2sync; opt; check -assert\nsat "+opts+" -prove "+prop+" 0 -show-inputs -show-outputs"
            log=yosys(cmd)
            phrase="no model found: SUCCESS!" if should_pass else "model found: FAIL!"
            (out/(name+".txt")).write_text(log[log.index("Solving problem with"):])
            need(phrase in log,(name,log[-1000:]))
            print(name,phrase,flush=True)
        bounded="-seq 10 -set-init-zero -set-at 1 main_ok 0"
        fixed="-seq 6 -set-init-zero -set main_ok 1 -set-at 1 main_ok 0 -set approve 0 -set-at 3 approve 1 -set-at 2 intent 0 -set-at 3 word_q 5121 -prove-skip 5"
        sat("styles","check_both","bad",src,bounded)
        sat("legacy","check_prior","mismatch",src,bounded)
        sat("helpers","check_both","side",src,bounded)
        sat("origin","check_both","origin_bad",src,fixed)
        top=(HOME/"still_ember.sv").read_text()
        # A forbidden shortcut merges a helper's low bit into the resident line.
        old="    still_ember #(.STYLE(2)) gate(.*);"
        need(top.count(old)==1,"mutation")
        (d/"proxy.sv").write_text(top.replace(old,"    still_ember #(.STYLE(2)) gate(.intent(intent | {1'b0,draft[0]}),.*);"))
        sat("proxy","check_both","origin_bad",src.replace("still_ember.sv","proxy.sv"),
            fixed+" -set intent 0 -set-at 2 draft_a 0 -set-at 2 draft_b 0 -set-at 3 draft_a 1 -set-at 3 draft_b 1 -set-at 6 blink 1",False)
        origin=(HOME/"ember_port.sv").read_text()
        (d/"no_pin.sv").write_text(origin.replace("measured_resident==RESIDENT","1'b1"))
        sat("no_pin","check_both","origin_bad",src.replace("ember_port.sv","no_pin.sv"),
            fixed+" -set measured_resident 226 -set-at 6 blink 1",False)
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),"--map-only" in sys.argv)
