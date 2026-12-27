"""Use this experiment's clocked public symbol paths and exercise the gate."""
from shared import *

def test(tmp,runs):
    trials=runs
    for name,seq,length in [("reader",trials[2]["reader"],13),
                            ("clean",trials[2]["actor"],2),("carry",trials[5]["actor"],13)]:
        need(len(seq)==length,"stimulus length")
        (tmp/(name+".mem")).write_text("".join(f"{v:03x}\n" for v in seq),encoding="ascii")
    patterns=[]
    for case in range(2):
        # Arbitrary full-width text fixtures, independent of the test replies.
        size=16-len(patterns)*5
        msg=(size<<144)|sum((i+1)<<(9*i) for i in range(size))
        patterns.append(f"{msg:039x}")
    (tmp/"packets.mem").write_text("\n".join(patterns)+"\n")
    paths=copy(tmp,GATE+["desk_tb.sv"])
    call(tmp,"iverilog","-g2012","-Wall","-s","desk_tb","-o","sim",*paths)
    logs=call(tmp,"vvp","sim").splitlines()
    def rows(s):
        return [[int(v) for v in l.split()[1:]] for l in logs if l.startswith(s+" ")]
    results=rows("TOTAL");pairs=rows("CARRY")
    need(results==[[16*512+32*64+15,16*479+16,155,24,15]],"case counts")
    need(pairs==[[0,0,0],[1,1,1]],"fault injection")
    print("PASS",results,pairs)
    return dict(counts=results[0],paths=pairs)
