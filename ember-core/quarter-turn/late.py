"""Sweep a delayed quadrature clock at fixed primary rate, under ideal digital edges."""
from quarter import *


def test(tmp,bits):
    def probe(src):
        path=src/"top.sv"
        s=change(read(path),"output wire match_here,","output wire raw_ok,match_here,")
        s=change(s,"    wire awake=reset_n","    assign raw_ok=candidate;\n    wire awake=reset_n")
        path.write_text(s,encoding="utf8")
    unit=build(tmp,bits,4,HERE/"late.cpp",probe)
    work=timebook(bits,4)["work"]
    rows=json.loads(old.run(tmp,unit,data=str(work)+"\n"))
    for i,(missed,steps,arm,reply) in enumerate(rows):
        need(missed==(i if i<=80 else -1) and steps==work,"stimulus")
        periods=(work+2*missed+3)//4 if missed>=0 else (work+1)//2
        need(reply==periods+11 and arm==reply-9,"clock count")
    last=max(v[0] for v in rows if v[3]<512)
    need(len(rows)==82 and rows[last][3]==511 and rows[last+1][3]==512,"crossing")
    print("PASS",bits,rows[last:last+2],rows[-1],flush=True)
    return dict(bits=bits,last=last,tests=rows)


if __name__=="__main__":both(test)
