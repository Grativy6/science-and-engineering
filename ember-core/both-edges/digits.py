"""Exhaust every admissible local radix-4 state using the shipping logic."""
from edges import Path,HERE,tempfile,read,json,sys,old,need


def test():
    with tempfile.TemporaryDirectory(prefix="radix-") as t:
        p=Path(t);src=p/"src";src.mkdir()
        wrapper=src/"digit_check.sv"
        wrapper.write_text("""module digit_check #(parameter integer BITS=32)(
            input wire [8:0] rem,den,
            input wire [32:0] quot,input wire [5:0] count,
            output wire [1:0] result,output wire [10:0] residue
        );
        typedef struct packed {logic [8:0] span;} divisor_t;
        divisor_t winner;
        assign winner.span=den;
        """+read(HERE/"divide.inc")+"""
        assign result=digit;
        assign residue=reduced;
        endmodule
        """,encoding="utf8")
        unit=old.build(p,32,"digit_check",list(map(str,[wrapper,HERE/"digit.cpp"])))
        out=json.loads(old.run(p,unit))
        need(out["first"]==512 and out["pairs"]==131584,"local states")
        print("PASS",out)
        return out


if __name__=="__main__":
    out=test()
    if len(sys.argv)==2:
        with Path(sys.argv[1]).open("x") as f:json.dump(out,f,indent=1)
