"""Inspect the private router and the public countdown separately."""
from pathlib import Path
import collections,json,subprocess as sp
from edges import words, four,need,sources
import re

def check(tmp,bits,dual):
    lanes=1
    tmp.mkdir()
    units=" ".join(f.name for f in sources(bits,tmp/"source",dual) if f.suffix==".sv")
    target=tmp/"structure.json"
    script=(f"read_verilog -sv {units}; chparam -set BITS {bits} first_light; "
            "hierarchy -check -top first_light; proc; opt; memory_collect; check -assert; "
            f"write_json {target}; memory_map; flatten; opt; check -assert; write_json {tmp/'flat.json'}")
    p=sp.run(["yosys","-p",script],cwd=tmp/"source",text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=150)
    if p.returncode:raise RuntimeError(p.stdout[-1100:])
    warnings=[s for s in p.stdout.splitlines() if s.startswith("Warning:")]
    need(all("Replacing memory" in w and "with list of registers" in w for w in warnings),warnings[:20])
    modules=json.loads(target.read_bytes())["modules"]
    top=modules["first_light"]
    walker=modules[top["cells"]["scanner"]["type"]]
    inputs=[n for n,v in walker["ports"].items() if v["direction"]=="input"]
    need(set(inputs)=={"clk","reset_n","start","route","offset","extent","seek","window"},"private route")
    timer=modules[walker["cells"]["timer"]["type"]]
    ti=[n for n,v in timer["ports"].items() if v["direction"]=="input"]
    need(set(ti)=={"clk","reset_n","start"},"timer receives private progress")
    need(walker["cells"]["timer"]["connections"]["finished"]==walker["ports"]["finished"]["bits"],"done source")
    scanner=top["cells"]["scanner"]["connections"]
    decoder=top["cells"]["decoder"]["connections"]
    for pin in ("window","seek","seek_last","seek_value"):
        need(scanner[pin]==decoder[pin],pin)
    need(len(scanner["route"])==4 and len(scanner["window"])==253,"private interface")
    need(sum(c["type"]==walker["cells"]["head"]["type"] for c in walker["cells"].values())==1,"head count")
    need(sum(c["type"]==walker["cells"]["tail"]["type"] for c in walker["cells"].values())==1,"tail count")
    tail=modules[walker["cells"]["tail"]["type"]]
    tail_inputs=[n for n,v in tail["ports"].items() if v["direction"]=="input"]
    need(set(tail_inputs)=={"clk","reset_n","run","load_mark","mark","part"},"tail interface")
    windows=modules[walker["cells"]["trays"]["type"]]
    window_inputs=[n for n,v in windows["ports"].items() if v["direction"]=="input"]
    need(set(window_inputs)=={"clk","reset_n","run","load_mark","mark","part"},"tray interface")
    prefix=modules[walker["cells"]["head"]["type"]]
    front_inputs=[n for n,v in prefix["ports"].items() if v["direction"]=="input"]
    need(set(front_inputs)=={"clk","reset_n","run","load_mark","mark","part","seek","window"},"prefix interface")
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
    need(not any("latch" in k for k in counts),"latch")
    mem=[v for v in walker["cells"].values() if v["type"]=="$mem_v2"]
    need(len(mem)==1 and sum(n for k,n in counts.items() if "mem" in k)==1,"one ROM")
    params=mem[0]["parameters"]
    sizes={k:int(params[k],2) for k in ("SIZE","WIDTH","RD_PORTS","WR_PORTS")}
    need(list(sizes.values())==[16,96,1,0],sizes)
    need(mem[0]["connections"]["RD_ADDR"]==walker["ports"]["route"]["bits"],"extra addressing")
    packed=sum(v<<(96*j) for j,v in enumerate(words(bits)))
    need(int(params["INIT"],2)==packed,"different ROM")
    need(sum(k["type"]==walker["cells"]["trays"]["type"] for k in walker["cells"].values())==1,"tray count")
    need(sum(k["type"]==top["cells"]["scanner"]["type"] for k in top["cells"].values())==1,"walk count")
    need(sum(k["type"]==top["cells"]["decoder"]["type"] for k in top["cells"].values())==1,"resolver count")
    need(sum(k["type"]==modules[top["cells"]["decoder"]["type"]]["cells"]["replay_phase"]["type"]
             for k in modules[top["cells"]["decoder"]["type"]]["cells"].values())==1,"one phase recovery")
    def ff(mod):
        n=[0,0]
        for c in mod.get("cells",{}).values():
            t=c["type"]
            if t in modules:
                m=ff(modules[t]);n[0]+=m[0];n[1]+=m[1]
            elif "dff" in t:
                n[int(c["parameters"]["CLK_POLARITY"],2)]+=len(c["connections"]["Q"])
        return n
    gate=ff(modules[top["cells"]["gate"]["type"]])
    need(gate[0]==0 and gate[1]>0,"public gate clock")
    boot=[ff(walker),ff(modules[top["cells"]["decoder"]["type"]])]
    need(all((v[0]>0)==dual and v[1]>0 for v in boot),"private clocks")
    modules=json.loads((tmp/"flat.json").read_bytes())["modules"]
    counts=walk("first_light")
    need(not any("mem" in k or "latch" in k for k in counts),"after mapping")
    neg,pos=ff(modules["first_light"])
    need((neg>0)==dual and pos>0,"edge counts")
    result=dict(bits=bits,dual=int(dual),rom=sizes,bytes=192,lanes=1,reg_rise=pos,
                reg_fall=neg,reg_total=pos+neg,gate_rising=gate[1],cells=sum(counts.values()),
                operators=dict(counts),warnings=len(warnings))
    print("PASS",bits,dual,"rising / falling bits",pos,neg,"abstract cells",sum(counts.values()),flush=True)
    return result

if __name__=="__main__":four(check)
