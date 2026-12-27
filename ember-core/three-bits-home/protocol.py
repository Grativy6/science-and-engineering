"""Synthetic protocol and unsafe numeric-prefix gate controls."""
from proof import materialize,FILES,HERE,need,call,main
import json

def test(tmp,runs):
    rows=runs[3:5]
    packed=[]
    for r in rows:
        symbols=r["actor"]
        need(len(symbols)<=16 and symbols[-1]==0,"token count")
        packed.extend([len(symbols),*symbols,*([0]*(16-len(symbols)))])
    need(len(packed)==34,"rows")
    (tmp/"vectors.mem").write_text("".join(f"{v:03x}\n" for v in packed),encoding="ascii")
    src=materialize(tmp,FILES[:5]+["tray.sv","tray_tb.sv"])
    def simulate(top,name):
        call(tmp,"iverilog","-g2012","-s",top,"-o","sim",*src)
        out=call(tmp,"vvp","sim")
        return [list(map(int,s.split()[1:])) for s in out.splitlines() if s.startswith(name+" ")]
    counts=simulate("tray_tb","SHELF")
    paths=simulate("prefix_tb","PREFIX")
    need(counts==[[10000,2048,2048,672]],"coverage")
    need(paths==[[0,1,1],[1,0,0]],"gate control")
    print("PASS",counts[0],"numeric prompt controls",paths)
    return dict(counts=counts[0],pulses=paths)
