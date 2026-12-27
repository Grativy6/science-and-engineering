"""Prove equality of protected histories under arbitrary reader and mail traffic."""
from shared import main,copy,need,call,GATE,ALL
import json

BASE=["ready","execute","credit","ask","spend","display","locked","seat","phase"]
WORLD=["mb_put","mb_discard","mb_ack","mb_read","mb_packet","inspect","clear"]
# The two physical engines have their own ROM and state connections.
# Mark all data returning to the reader as arbitrary too.
def netlist(tmp,name,sources):
    cmds=("read_verilog -sv "+" ".join(sources)+f"; hierarchy -check -top {name}; proc; flatten; opt; memory -nomap; opt; check -assert; write_json {name}.json")
    call(tmp,"yosys","-Q","-p",cmds)
    module=json.loads((tmp/(name+".json")).read_bytes())["modules"][name]
    ports=module["ports"]
    sources=set()
    for pin,p in ports.items():
        if p["direction"]=="input" and (pin.startswith("r_") or pin in WORLD):
            sources.update(p["bits"])
    required=173 if name=="two_desks" else 517
    need(len(sources)==required and all(isinstance(x,int) for x in sources),"world coverage")
    edges={}
    for cell in module["cells"].values():
        dirs=cell["port_directions"];conn=cell["connections"]
        need(set(conn)==set(dirs) and all(x in ("input","output") for x in dirs.values()),"unknown ports")
        inputs={i for k,b in conn.items() if dirs[k]=="input" for i in b if isinstance(i,int)}
        for k,b in conn.items():
            if dirs[k]=="output":
                for bit in b:
                    if isinstance(bit,int):edges.setdefault(bit,set()).update(inputs)
    def closure(pins):
        work=[i for pin in pins for i in ports[pin]["bits"] if isinstance(i,int)]
        seen=set()
        while work:
            i=work.pop()
            if i in seen:continue
            seen.add(i);work.extend(edges.get(i,()))
        return seen
    outputs={pin for pin,p in ports.items() if p["direction"]=="output"}
    protected=set(BASE)|{p for p in outputs if p.startswith("l_") or p=="denied_events"}
    core=closure(protected)
    need(not sources&core,"reader to action path")
    visible=closure(outputs-protected)
    need((visible&sources)==sources,("missing reader input bits",len(sources-visible)))
    board=closure(["suggests_question"])&set(ports["mb_packet"]["bits"])
    need(len(board)>0,"review status is disconnected")
    if name=="desk_lab":
        need(set(ports["mb_packet"]["bits"])<=closure(["r_piece"]),"mail to reader")
        need(set(ports["mb_packet"]["bits"])<=closure(["unsafe_events"]),"missing exposure in control")
        need(set(ports["local_text"]["bits"])<=closure(["display"]),"private control disconnected")
    result=dict(inputs=required,protected=sorted(protected),reached=0,preview_bits=len(board))
    print("PASS",name,required,"outside bits, protected paths 0, possible inbox to preview paths",len(board),flush=True)
    if name=="two_desks":
        # Observe sequential dependencies of the protected ports. Only a
        # read-only output and a net name are appended to the flattened module.
        regs=sorted({i for c in module["cells"].values() if "dff" in c["type"].lower()
                     for i in c["connections"]["Q"] if i in core})
        need(regs,"no protected registers")
        result["state_bits"]=len(regs)
        module["attributes"].pop("top",None)
        module["ports"]["observed_q"]=dict(direction="output",bits=regs)
        module["netnames"]["observed_q"]=dict(hide_name=0,bits=regs,attributes={})
        (tmp/"observed.json").write_text(json.dumps({"modules":{name:module}}))
        top=(tmp/"compare.sv").read_text().replace("NUMREGS",str(len(regs)))
        (tmp/"miter.sv").write_text(top)
    return result

def test(tmp):
    files=copy(tmp,ALL)
    copy(tmp,["compare.sv"])
    gates=netlist(tmp,"two_desks",files[:len(GATE)])
    pair=netlist(tmp,"desk_lab",files)
    prefix=("read_json observed.json; read_verilog -sv miter.sv; prep -top compare -flatten; "
            "memory_map; async2sync; opt; check -assert; sat ")
    q="-verify -tempinduct -seq 2 -maxsteps 8 -prove different 0"
    out=call(tmp,"yosys","-Q","-p",prefix+q)
    need("Induction step proven: SUCCESS!" in out,out[-730:])
    print("PASS paired induction on controls and",gates["state_bits"],"state bits",flush=True)
    return dict(control=gates,integrated=pair,induction=q,verdict="induction passed")

if __name__=="__main__":main(test)
