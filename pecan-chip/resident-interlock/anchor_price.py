"""Price a mask compiled into the traces, explicitly count the exposed bank wires."""
from anchor_root import *
import anchor_run as sim
from edge_price import audit
from writer_price import fanout
import json,re
def edges(log):
    return "\n".join(l for l in log.splitlines() if l.startswith(("row ","end ","PASS ")))
def input_mask(m,k):
    drivers={b for c in m["cells"].values() for n,d in c["port_directions"].items() if d=="input" for b in c["connections"][n]}
    return sum((1<<j) for j,b in enumerate(m["ports"][k]["bits"]) if b in drivers)
def output_mask(m,k):
    bits=m["ports"][k]["bits"]
    need(all(type(b)==int or b=="0" for b in bits),(k,bits))
    return sum(1<<j for j,b in enumerate(bits) if type(b)==int)
def main(out):
    out.mkdir();all_rows=[];versions={}
    for name,mask in LAYOUTS.items():
        items=list(sim.plans([mask]))
        with tempfile.TemporaryDirectory(prefix="wire-home-") as wd:
            d=Path(wd);prepare(d,[]);files=assemble(d,mask)
            (d/"trial.sv").write_text(sim.fixture());(d/"commands.txt").write_text(sim.vectors(items))
            versions[name]=pins(d,files+["trial.sv","commands.txt"])
            execute(d,"iverilog","-g2012","-s","row_trial","-o","sim",*files,"trial.sv")
            original=execute(d,"vvp","sim",timeout=58)
            summary,_=sim.score(items,sim.parse(original,items))
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            lib=sha(d/"cells.lib");engine=sha(d/"usr/bin/berkeley-abc")
            for reverse in (False,True):
                ys=f"""read_verilog -sv {' '.join(files[::-1] if reverse else files)}
synth -top sealed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json net.json
write_verilog -noattr net.v"""
                log=execute(d,"yosys","-Q","-T","-p",ys)
                design=json.loads((d/"net.json").read_bytes())["modules"]["sealed_ink"]
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1])
                audit_out=audit(design)
                count=dict(cells=len(design["cells"]),ff=sum(audit_out["domains"].values()),area=area)
                wires={k:input_mask(design,k) for k in ("trial_mask","inside_read","card_read","card_label")}
                wires.update({k:output_mask(design,k) for k in ("inside_set","card_set")})
                need(wires==dict(trial_mask=0,inside_read=mask,card_read=127^mask,card_label=0 if mask==127 else 255,
                                 inside_set=mask,card_set=127^mask),wires)
                reach=fanout(design,("helper","draft_a","draft_b","relay","suggestion","back","trial_mask","ref_ok","card_label","card_read"))
                need(all(reach[v]==["draft"] for v in ("helper","draft_a","draft_b")),"helper")
                need(not any(reach[v] for v in ("back","suggestion","relay","trial_mask")),"board")
                need(reach["ref_ok"]==["effects"] and all(a["direct"] and a["flops"]==1 for a in audit_out["lamps"]),"clock")
                execute(d,"iverilog","-g2012","-s","row_trial","-o","mapped","models.v","net.v","trial.sv")
                mapped=execute(d,"vvp","mapped",timeout=60)
                if edges(mapped)!=edges(original):
                    differences=[(j,x,y) for j,(x,y) in enumerate(zip(edges(mapped).splitlines(),edges(original).splitlines())) if x!=y]
                    (out/f"{name}-mismatch.txt").write_text("\n".join(map(str,differences[:7])))
                    need(False,(name,"mapping",len(differences)))
                n=edges(mapped).count("row ")
                print(name,int(reverse),count,wires,len(items),n,flush=True)
                all_rows.append(dict(layout=name,rev=reverse,mask=mask,counts=count,pins=wires,reach=reach,boundary=audit_out,
                   tests=len(items),samples=n,transcript=digest(edges(mapped)),result=summary,script=ys,net=sha(d/"net.v")))
    save(out/"price.json",dict(versions=versions,lib=lib,engine=engine,rows=all_rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
