"""Compare the actual original and ranked shape selection for all rank inputs."""
from pathlib import Path
import json,subprocess,sys,tempfile
import ranked
from narrow import quarter,need

def function(name,p):
    s=(p/"phase.sv").read_text()
    start=s.index("integer left_rank,")
    s=s[start:s.index("    end\n",s.index("bb1=",start))+7]
    s=s.replace("always @* begin","begin")
    s=s.replace("packet.width","w").replace("packet.x","x").replace("packet.q","q").replace("packet.p","p")
    s=s[:s.index("shape='0;legal_shape=")]
    s=s.replace("reg [35:0] shape;","")
    return ("function automatic [70:0] "+name+"(input [7:0] w,input [12:0] index);\n"
            "reg [8:0] x;\n"+s.replace("nw=","x=9'd511;nw=",1)+
            f"{name}={{chosen_shape,left_rank[31:0],ax[18:0],ay[18:0]}};\nend endfunction\n")

def test(root,bits):
    orig,fast=root/"original",root/"ranked"
    quarter.sources(bits,orig,2)
    ranked.sources(bits,fast)
    source="module tb;localparam integer BITS="+str(bits)+";\n"+function("old_rank",orig)+function("new_rank",fast)+"""
    integer w,j,hits;
    reg [70:0] a,b;
    initial begin
      hits=0;
      for(w=1;w<=6;w=w+1)for(j=0;j<8192;j=j+1)begin
        a=old_rank(w,j); b=new_rank(w,j);
        if(a!==b || ^a===1'bx || (a[70] && a[69:38]>63))$fatal(1,"rank");
        if(a[70])hits=hits+1;
      end
      $display("%0d",hits);
    end endmodule
    """
    (root/"compare.sv").write_text(source)
    subprocess.run(["iverilog","-g2012","-o","compare","compare.sv"],cwd=root,check=True)
    hits=int(subprocess.check_output(["vvp","compare"],cwd=root,text=True))
    need(hits>0,"empty")
    print("PASS",bits,"all 49152 shape slots",hits,"chosen")
    return dict(bits=bits,checked=6*8192,selected=hits)

if __name__=="__main__":
    rows=[]
    for b in [32,33]:
        with tempfile.TemporaryDirectory() as tmp:rows.append(test(Path(tmp),b))
    with open(sys.argv[1],"x") as f:json.dump(rows,f,indent=1)
