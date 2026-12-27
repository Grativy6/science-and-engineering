"""Solver and flattened netlist checks, including the three-wire cut."""
from pathlib import Path
import sys,json,tempfile,shutil,subprocess as sp
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"two-desks"))
from shared import need,call,copy,main
sys.path.pop(0)
FILES=["../../pecan-chip/save-my-seat/seat_reader.sv","../../pecan-chip/the-last-word/dock_owner.sv",
       "../may-i-ask/ask_port.sv","../just-the-messenger/messenger.sv","../two-desks/two_desks.sv",
       "../ember_core.sv","../math_unit.sv","../first-layer/row_math.sv",
       "../whole-model/piece_picker.sv","../whole-model/whole_ember.sv","../two-desks/desk_lab.sv",
       "tray.sv","home_lab.sv","properties.sv"]

def materialize(work,files):
    for p in files:shutil.copyfile(HERE/p,work/Path(p).name)
    return [Path(p).name for p in files]

def graph(tmp,files):
    cmds=("read_verilog -sv "+" ".join(files)+
          "; hierarchy -check -top home_lab; proc; flatten; opt; memory -nomap; opt; check -assert; write_json home.json")
    call(tmp,"yosys","-Q","-p",cmds)
    mod=json.loads((tmp/"home.json").read_bytes())["modules"]["home_lab"]
    ports=mod["ports"]
    edges={}
    for c in mod["cells"].values():
        x=c["connections"];d=c["port_directions"]
        need(set(x)==set(d) and all(t in ("input","output") for t in d.values()),"opaque")
        sources={v for k,vals in x.items() if d[k]=="input" for v in vals if isinstance(v,int)}
        for k,vals in x.items():
            if d[k]=="output":
                for v in vals:
                    if isinstance(v,int):edges.setdefault(v,set()).update(sources)
    def bits(names):
        return {v for p in names for v in ports[p]["bits"] if isinstance(v,int)}
    def cone(names,cut=()):
        stack=list(bits(names));seen=set()
        while stack:
            x=stack.pop()
            if x in seen or x in cut:continue
            seen.add(x);stack.extend(edges.get(x,()))
        return seen
    ext=bits([p for p,v in ports.items() if v["direction"]=="input" and
              (p.startswith(("mb_","r_")) or p in ("inspect","clear"))])
    other=bits(["book","quantity","measured_four","store_done"])
    protect=["display","ask","spend","credit","execute","phase","seat","ready","locked",
             "denied_events"]+[p for p,v in ports.items() if v["direction"]=="output" and p.startswith("l_")]
    shelf=["saved","preview","uncorroborated","trays","spare","known","saving","shelf_locked",
           "claimed_trays","claimed_spare"]
    cut=bits(["candidate"])
    need(len(cut)==3 and len(ext)==517,"port dimensions")
    need(not (cone(protect)&(ext|other|cut|bits(shelf))),"unauthorized path")
    need(not (cone(shelf,cut)&ext),"bypass")
    need(cut<=cone(["saved"]) and cut<=cone(["trays"]),"unreachable lesson")
    need(bits(["mb_packet"])<=cone(["r_piece"]) and bits(["mb_packet"])<=cone(["saved"]),"vacuous read")
    # A structural path includes invalid encodings via the format check.
    # The distinct semantic property for accepted headers is proved below.
    print("PASS integrated gate and home cut",len(ext),len(other),len(cut),flush=True)
    return dict(outside=len(ext),controls=len(other),cut=len(cut),bypass=0,action=0)

def prove(tmp):
    files=materialize(tmp,FILES)
    g=graph(tmp,files[:-1])
    tests=[]
    prefix="read_verilog -sv "+" ".join(files)+"; "
    for top,q,expected in [
      ("rule_check","-verify -prove bad 0","no model found: SUCCESS!"),
      ("planner_check","-verify -prove bad 0","no model found: SUCCESS!"),
      ("same_lesson","-verify -tempinduct -seq 2 -maxsteps 10 -prove bad 0","Induction step proven: SUCCESS!"),
      ("witnessed_write","-verify -seq 32 -set-at 1 reset_n 0 -prove bad 0","no model found: SUCCESS!"),
      ("witnessed_write","-falsify -seq 20 -set-at 1 reset_n 0 -prove success 0","model found: FAIL!")]:
        out=call(tmp,"yosys","-Q","-p",prefix+"prep -top "+top+
             " -flatten; memory_map; async2sync; opt; check -assert; sat "+q)
        need(expected in out,out[-1100:])
        tests.append(dict(top=top,command=q,expected=expected))
        print("PASS",top,q,flush=True)
    return dict(cone=g,checks=tests)
if __name__=="__main__":main(prove)
