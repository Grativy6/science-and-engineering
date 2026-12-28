"""Check real phases on split intervals and single-event withdrawals."""
from ends import *
import json,tempfile

def test(temp,b,slots,profile):
    temp.mkdir()
    src=temp/"src"
    files=sources(b,src,slots)
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","    output wire rev,revealed,inside_replay,match_here,")
    top.write_text(change(s,"    wire awake=reset_n","""    assign inside_replay=private_stage==7;
    assign rev=decoder.reverse_side;
    assign revealed=private_stage==7 && (decoder.hit_phase || decoder.winner.kind<9);
    wire awake=reset_n"""))
    files.extend(old.PREV/f for f in old.EARLIER)
    exe=old.build(temp,b,"first_light",list(map(str,files+[HERE/"pulse.cpp"])),
              ("-CFLAGS",f"-DSLOTS={slots}"))
    specs={}
    for j,pair in enumerate(profile["ends"]):
        for rec in pair:
            if rec is None:continue
            delay,key,kind,shift,tag,rev,*_=rec
            specs[key]=(rev,delay)
            if shift:specs.setdefault(key-1,(0,0))
    t=schedule(b,slots)
    args=f'{len(specs)} {t["capture"]} {t["ready"]} {t["reply"]}\n'
    args+="".join(f"{k} {v[0]} {v[1]}\n" for k,v in sorted(specs.items()))
    res=json.loads(old.run(temp,exe,data=args))
    need(res["cases"]==len(specs) and res["reverse"]==sum(v[0] for v in specs.values()),"coverage")
    need(res["faults"]==27 and res["clean"]==2,"vetoes")
    print("PASS",b,slots,res,flush=True)
    return res

if __name__=="__main__":
    plan=json.loads(Path(sys.argv[1]).read_bytes())
    with tempfile.TemporaryDirectory() as td:
        rows=[test(Path(td)/f"{b}-{slots}",b,slots,plan[b-32]) for b in (32,33) for slots in [8,7]]
    with open(sys.argv[2],"x") as f:json.dump(rows,f,indent=1)
