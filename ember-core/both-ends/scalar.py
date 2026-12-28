"""Extract generated operators. Compare against scalar counts and ordered filters."""
from ends import *
import tempfile
import json
from pathlib import Path
def check(tmp,bits):
    src=tmp/"src"
    sources(bits,src,8)
    d=read(src/"resolve.sv")
    f=read(src/"prefix.sv")
    funcs=f[f.index("    function automatic integer ones("):f.index("    wire striped=")]
    pack=d[d.index("    integer j3;"):d.index("    wire [12:0] replay_index")]
    head=d[d.index("    wire [2:0] head="):d.index("    wire [1:0] digit=")].replace("winner.span","span")
    code="""module scalar #(parameter integer BITS=32)(
      input wire [5:0] active_digits, input wire [12:0] phase_index,
      input wire reverse_side, input wire [8:0] span, input wire [32:0] quot,
      input integer width_arg,h,ks,trim_arg,residue,
      output wire [12:0] count,member,
      output wire [2:0] digit3,remain3,
      output wire [31:0] contribution);
    """+funcs+pack+head+"""
    assign count=combinations;assign member=unpacked;
    assign digit3=head_digit;assign remain3=head_rem;
    assign contribution=stripe(residue,width_arg,h,ks,trim_arg);
    endmodule
    """
    tmp.mkdir(exist_ok=True)
    source=src/"scalar.sv";source.write_text(code)
    unit=old.build(tmp,bits,"scalar",[str(source),str(HERE/"scalar.cpp")])
    result=json.loads(old.run(tmp,unit))
    need(result['heads']==2048 and result['codes']==8192 and result["widths"]>0,"coverage")
    print("PASS",bits,result,flush=True)
    return result
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as root:
        rows=[]
        for b in (32,33):
            t=Path(root)/str(b);t.mkdir()
            rows.append(check(t,b))
        with open(sys.argv[1],"x") as f:json.dump(rows,f,indent=1)
