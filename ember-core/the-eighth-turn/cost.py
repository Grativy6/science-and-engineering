"""Inspect the private router and the public countdown separately."""
from pathlib import Path
import collections,json,subprocess as sp
from eight import both,need,sources
import re

def check(tmp,bits):
    lanes=1
    tmp.mkdir()
    units=" ".join(f.name for f in sources(bits,tmp/"source",True) if f.suffix==".sv")
    target=tmp/"structure.json"
    script=(f"read_verilog -sv {units}; chparam -set BITS {bits} first_light; "
            "hierarchy -check -top first_light; proc; opt; check -assert; "
            f"write_json {target}")
    p=sp.run(["yosys","-p",script],cwd=tmp/"source",text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=150)
    if p.returncode:raise RuntimeError(p.stdout[-1100:])
    warnings=[s for s in p.stdout.splitlines() if s.startswith("Warning:")]
    need(all("Replacing memory" in w and "with list of registers" in w for w in warnings),warnings[:20])
    modules=json.loads(target.read_bytes())["modules"]
    top=modules["first_light"]
    walker=modules[top["cells"]["scanner"]["type"]]
    inputs=[n for n,v in walker["ports"].items() if v["direction"]=="input"]
    need(set(inputs)=={"clk","reset_n","start","route","seek","window"},"private route")
    timer=modules[walker["cells"]["timer"]["type"]]
    ti=[n for n,v in timer["ports"].items() if v["direction"]=="input"]
    need(set(ti)=={"clk","reset_n","start"},"timer receives private progress")
    need(walker["cells"]["timer"]["connections"]["finished"]==walker["ports"]["finished"]["bits"],"done source")
    scanner=top["cells"]["scanner"]["connections"]
    decoder=top["cells"]["decoder"]["connections"]
    for pin in ("window","seek","seek_last","seek_value"):
        need(scanner[pin]==decoder[pin],pin)
    need(len(scanner["route"])==3 and len(scanner["window"])==253,"private interface")
    need(sum(c["type"]==walker["cells"]["head"]["type"] for c in walker["cells"].values())==1,"head count")
    need(sum(c["type"]==walker["cells"]["tail"]["type"] for c in walker["cells"].values())==1,"tail count")
    tail=modules[walker["cells"]["tail"]["type"]]
    tail_inputs=[n for n,v in tail["ports"].items() if v["direction"]=="input"]
    need(set(tail_inputs)=={"clk","reset_n","run","crate_part"},"tail interface")
    windows=modules[walker["cells"]["trays"]["type"]]
    window_inputs=[n for n,v in windows["ports"].items() if v["direction"]=="input"]
    need(set(window_inputs)=={"clk","reset_n","run","last_trays"},"tray interface")
    prefix=modules[walker["cells"]["head"]["type"]]
    front_inputs=[n for n,v in prefix["ports"].items() if v["direction"]=="input"]
    need(set(front_inputs)=={"clk","reset_n","run","spare_part","seek","window"},"prefix interface")
    # The only feedback to start is the outer decoder state. It is equal to
    # IDLE only before the first post-reset edge, never reentered until reset.
    need(top["cells"]["decoder"]["connections"]["item"]==top["cells"]["scanner"]["connections"]["item"],
         "wrong bus")
    need(len(top["cells"]["decoder"]["connections"]["item"])==253,"candidate width")
    def walk(name):
        mod=modules[name]
        need("blackbox" not in mod.get("attributes",{}),name)
        counts=collections.Counter()
        for cell in mod.get("cells",{}).values():
            k=cell["type"]
            if k in modules:
                counts.update(walk(k))
            else:
                need(k.startswith("$"),"unknown cell")
                counts[k]+=1
        return counts
    counts=walk("first_light")
    need(not any("mem" in k or "latch" in k for k in counts),"memory or latch")
    paths={}
    for unit,entity in (("prefix","front"),("windows","windows"),("skip","skip"),("phase","recover")):
        cmd=(f"read_verilog -sv {unit}.sv; chparam -set BITS {bits} {entity}; hierarchy -check -top {entity}; "
             "proc; flatten; opt; check -assert; ltp -noff")
        log=sp.run(["yosys","-p",cmd],cwd=tmp/"source",stdout=sp.PIPE,stderr=sp.STDOUT,
                   check=True,text=True,timeout=120).stdout
        levels=re.findall(r"Longest topological path in \S+ \(length=(\d+)\)",log)
        need(len(levels)==1 and "loop detected" not in log.lower(),entity)
        paths[unit]=int(levels[0])
    result=dict(bits=bits,paths=paths,timer_inputs=ti,lanes=lanes,front_inputs=front_inputs,window_inputs=window_inputs,tail_inputs=tail_inputs,inputs=inputs,internal_bus=253,register_expansion_warnings=len(warnings),
                checks="hierarchy, processes, connectivity and no memory cells",operations=dict(counts))
    print("PASS Yosys",bits,"scanner inputs",inputs,"internal bus",253,
          "abstract cells",sum(counts.values()),"no latch or addressable memory",flush=True)
    return result

if __name__=="__main__":both(check)
