"""Elaborate and inspect processes for each width. No target timing library."""
from pathlib import Path
import collections,json,subprocess as sp
from build import HERE,main,need
from measure import DUT

def check(tmp,bits):
    tmp.mkdir()
    units=" ".join(f for f in DUT if f.endswith(".sv"))
    target=tmp/"structure.json"
    script=(f"read_verilog -sv {units}; chparam -set BITS {bits} first_light; "
            "hierarchy -check -top first_light; proc; opt; check -assert; "
            f"write_json {target}")
    p=sp.run(["yosys","-p",script],cwd=HERE,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=150)
    if p.returncode:raise RuntimeError(p.stdout[-1100:])
    warnings=[s for s in p.stdout.splitlines() if s.startswith("Warning:")]
    need(all("Replacing memory" in w and "with list of registers" in w for w in warnings),warnings[:20])
    modules=json.loads(target.read_bytes())["modules"]
    top=modules["first_light"]
    walker=modules[top["cells"]["scanner"]["type"]]
    inputs=[n for n,v in walker["ports"].items() if v["direction"]=="input"]
    need(set(inputs)=={"clk","reset_n","start"},"scanner interface")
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
    result=dict(bits=bits,inputs=inputs,internal_bus=253,register_expansion_warnings=len(warnings),
                checks="hierarchy, processes, connectivity and no memory cells",operations=dict(counts))
    print("PASS Yosys",bits,"scanner inputs",inputs,"internal bus",253,
          "abstract cells",sum(counts.values()),"no latch or addressable memory",flush=True)
    return result

if __name__=="__main__":main(check)
