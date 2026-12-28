"""Measure the latest private packet in every section, then remove one event."""
from quarter import *


def inspect(tmp,bits,rate):
    tmp.mkdir()
    src=tmp/"src"
    files=sources(bits,src,rate,True,CUT)
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","""    output wire reveal,pre,scan,skip_step,chosen_ok,chosen_bad,dividing,
    output wire match_here,""")
    s=change(s,"    wire awake=reset_n","""    assign reveal=private_stage==7 && (decoder.hit_phase || decoder.winner.kind<9);
    assign pre=private_stage==7;
    assign scan=scanner.expand;
    assign skip_step=scanner.live && scanner.skip_now;
    assign chosen_ok=candidate;assign chosen_bad=fault;
    assign dividing=private_stage==2;
    wire awake=reset_n""")
    top.write_text(s)
    files.extend(old.PREV/f for f in old.EARLIER)
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[HERE/"witness.cpp"])),
                   ("-CFLAGS",f"-DEVENTS={rate}"))
    info=profiles[bits-32]
    need(info["maximum"]==PEAK[bits],"budget")
    args=str(CUT)+" "+" ".join(map(str,timebook(bits,rate,True,CUT).values()))+"\n"
    for path in info["paths"]:
        args+="".join(f"{i} {s} {p}\n" for i,s,p in zip(path["keys"],path["runs"],path["peaks"],strict=True))
    out=json.loads(old.run(tmp,unit,data=args))
    need(len(out["rows"])==48 and out["limits"]==(2 if bits==32 else 1),"witnesses")
    print("PASS",bits,rate,"cut",CUT,"limits",[r for r in out["rows"] if r[2]+r[3]==PEAK[bits]],flush=True)
    return out


if __name__=="__main__":
    profiles=json.loads(Path(sys.argv.pop(1)).read_bytes())
    CUT=int(sys.argv.pop(1))
    run_all(inspect)
