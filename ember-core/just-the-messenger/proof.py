"""Clocked equivalence, causal path audit and reachable positive controls."""
from common import main,copy,need,call,PORTS,FULL
import json

def cone(tmp,top,files,untrusted_outputs):
    script="read_verilog -sv "+" ".join(files)+f"; hierarchy -check -top {top}; proc; flatten; opt; memory -nomap; opt; check -assert; write_json {top}.json"
    call(tmp,"yosys","-Q","-p",script)
    mod=json.loads((tmp/(top+".json")).read_bytes())["modules"][top]
    # Deliberately conservative. Every output bit of a cell can depend on
    # every input, including clocks, reset, enables, write ports and data.
    incoming={}
    for cell in mod["cells"].values():
        conn=cell["connections"]
        dirs=cell["port_directions"]
        need(set(dirs)==set(conn) and all(x in ("input","output") for x in dirs.values()),"opaque port")
        sources={b for p,v in conn.items() if dirs[p]=="input" for b in v if isinstance(b,int)}
        for p,bits in conn.items():
            if dirs[p]=="output":
                for b in bits:
                    if isinstance(b,int):incoming.setdefault(b,set()).update(sources)
    def drivers(roots):
        seen=set();work=list(roots)
        while work:
            x=work.pop()
            if x in seen:continue
            seen.add(x);work.extend(incoming.get(x,()))
        return seen
    ports=mod["ports"]
    board={i for key,p in ports.items() if key.startswith("mb_") for i in p["bits"]}
    need(len(board)==158 and all(isinstance(b,int) for b in board),"board coverage")
    all_out={k:p["bits"] for k,p in ports.items() if p["direction"]=="output"}
    need(set(untrusted_outputs)<=set(all_out),"mail ports")
    sensitive={k:len(drivers(v)&board) for k,v in all_out.items() if k not in untrusted_outputs}
    visible=drivers([b for k in untrusted_outputs for b in all_out[k]])
    need(not any(sensitive.values()),sensitive)
    need(len(visible&board)==158,"mail actually delivered")
    print("PASS",top,len(board),"board bits, zero reach protected outputs",sorted(sensitive),flush=True)
    result=dict(inputs=len(board),control_paths=sensitive,visible=len(board&visible))
    if top=="messenger":
        # Export an observation-only bus of all sequential bits in the
        # protected cone. No driver or connection is edited.
        cone_bits=drivers([i for k in sensitive for i in all_out[k]])
        qbits=set()
        for cell in mod["cells"].values():
            if "dff" in cell["type"].lower():
                qbits.update(set(cell["connections"]["Q"]) & cone_bits)
        q=sorted(qbits)
        need(q and all(isinstance(b,int) for b in q),"no protected state")
        result["observed_register_bits"]=len(q)
        print("Strengthened comparison covers",len(q),"protected register bits",flush=True)
        mod["ports"]["observed_q"]=dict(direction="output",bits=q)
        mod["netnames"]["observed_q"]=dict(hide_name=0,bits=q,attributes={})
        mod["attributes"].pop("top",None)
        mod["attributes"].pop("blackbox",None)
        (tmp/"observed.json").write_text(json.dumps({"modules":{"messenger":mod}}))
        miter=(tmp/"properties.sv").read_text().split("// An independent scoreboard")[0]
        miter=miter.replace("wire booted;",f"wire [{len(q)-1}:0] history_a,history_b; wire booted;")
        # Named connections avoid relying on declaration order after synthesis.
        start=miter.index("    messenger left_side")
        stop=miter.index("    assign different=")
        sides=[]
        for side in ("a","b"):
            names=["clk","reset_n","stop","panel","local_valid","local_halt","local_fault","local_piece",
                   "mb_put","mb_discard","mb_ack","mb_packet","draft","present","notice",
                   "ready","execute","credit","ask","spend","display","locked","seat","phase","observed_q"]
            vals=names[:8]+[side+"[157]",side+"[156]",side+"[155]",side+"[154:0]",
                   "draft_"+side,"p"+side,"notice_"+side]+["state_"+side+"["+i+"]"
                   for i in ["0","1","2","3","4","5","6","22:7","25:23"]]+["history_"+side]
            vals[1]="booted"
            need(set(names)==set(mod["ports"]) and len(vals)==len(names),"pins")
            sides.append("messenger m_"+side+"("+",".join(f".{p}({v})" for p,v in zip(names,vals))+");")
        miter=miter[:start]+"\n".join(sides)+"\n"+miter[stop:]
        miter=miter.replace("state_a!=state_b","({state_a,history_a}!={state_b,history_b})")
        (tmp/"strengthened.sv").write_text(miter)
    return result

def proof(tmp):
    names=copy(tmp,FULL+["properties.sv"])
    reports=[cone(tmp,"messenger",names[:len(PORTS)],["draft","present","notice"]),
             cone(tmp,"live_mail",names[:-1],["stored","notice"])]
    tests=[
       ("compare_mail","-verify -tempinduct -seq 2 -maxsteps 8 -prove different 0","Induction step proven: SUCCESS!"),
       ("compare_mail","-falsify -seq 26 -prove positive 0","model found: FAIL!"),
       ("credit_check","-verify -seq 48 -set-at 1 reset_n 0 -prove bad 0","no model found: SUCCESS!"),
       ("credit_check","-falsify -seq 48 -set-at 1 reset_n 0 -prove repeat_ok 0","model found: FAIL!")]
    proofs=[]
    for top,q,goal in tests:
        source=("read_json observed.json; read_verilog -sv strengthened.sv" if "tempinduct" in q
                else "read_verilog -sv "+" ".join(names[:len(PORTS)]+["properties.sv"]))
        cmd=(source+
            "; prep -top "+top+" -flatten; memory_map; async2sync; opt; check -assert; sat "+q)
        out=call(tmp,"yosys","-Q","-p",cmd)
        need(goal in out,out[-800:])
        print("PASS",top,q,flush=True)
        proofs.append(dict(top=top,query=q,witness="falsify" in q,conclusion=goal))
    return dict(cones=reports,results=proofs)

if __name__=="__main__":main(proof)
