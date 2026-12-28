"""Exercise the generated SystemVerilog subexpressions against wider integers."""
from pathlib import Path
import sys,json,tempfile,subprocess
import scaled,quick
from narrow import quarter,need

def extract(s,prefix):
    rows=[l.strip() for l in s.splitlines() if l.strip().startswith(prefix)]
    need(len(rows)==1,(prefix,rows))
    return rows[0]

def check(tmp):
    new=tmp/"test"
    old=tmp/"old"
    scaled.sources(32,new)
    quarter.sources(32,old,2)
    g=(new/"gate.sv").read_text()
    p=(new/"phase.sv").read_text()
    r=(new/"resolve.sv").read_text()
    a=(new/"skip.sv").read_text()
    for bits in [33]:
        other=tmp/str(bits)
        scaled.sources(bits,other)
        for f in ["resolve.sv","gate.sv","phase.sv","skip.sv"]:
            actual=(other/f).read_text()
            for l in {"resolve.sv":["pos=ord<","first=low+"],"gate.sv":["residue=","bill=","trays="],
                      "phase.sv":["g=15","turn=","n=((","choice=(j==6)"],"skip.sv":["r0=","r1="]}[f]:
                need(extract(actual,l)==extract((new/f).read_text(),l),"divergent expression")
    def functions(text):
        return text[text.index("function automatic integer trays"):text.index("function automatic integer boundary")]
    src="""module tb;
    integer a,period,residue,yy,cap,n,k,i,ord,choice,j,code,first,low,pos;
    integer s,r0,r1,gap,far_gap,j0,width_arg,g,turn,m,z,orig,expected,t;
    reg [12:0] index;
    reg [8:0] mass_y;
    """+functions((old/"gate.sv").read_text()).replace("trays","trays_wide").replace("bill","bill_wide")+functions(g)+"""
    initial begin
      for(n=0;n<=510;n=n+1)for(cap=-511;cap<=518;cap=cap+1) begin
        if(trays(n,cap)!==trays_wide(n,cap) || bill(n,cap)!==bill_wide(n,cap)) $fatal(1,"bill");
      end
      // yy-a covers every integer from -255 to 511 for every period.
      for(period=1;period<=511;period=period+1)for(t=-255;t<=511;t=t+1)begin
        yy=t<0?0:t;a=t<0?-t:0;
        """+extract(g,"residue=")+"""
        if(residue!==((yy+period*256-a)%period))$fatal(1,"period");
      end
      for(j0=1;j0<=7;j0=j0+1)for(s=0;s<=300;s=s+1)
      for(width_arg=1;width_arg<=6;width_arg=width_arg+1)begin
        """+extract(a,"r0=")+extract(a,"r1=")+"""
        if(gap!==(j0-s%j0)%j0 || far_gap!==(j0-(s+width_arg)%j0)%j0)$fatal(1,"wait");
      end
      for(n=1;n<=8;n=n+1)for(ord=0;ord<=2048;ord=ord+1)begin
        low=7;
        """+extract(r,"pos=ord<")+extract(r,"first=low+")+"""
        if(ord<2048 && (pos!==ord/n || first!==low+ord%n))$fatal(1,"slot");
        if(ord>=2048 && pos<=255)$fatal(1,"overflow");
      end
      for(z=0;z<8192;z=z+1)begin
        index=z;code=z;
        for(j=6;j>=0;j=j-1)begin
          """+extract(p,"choice=(j==6)")+"""
          if(choice!==(j==6?0:code%3))$fatal(1,"choice");
          if(j!=6)code=code/3;
        end
      end
      for(z=0;z<512;z=z+1)for(k=1;k<=7;k=k+1)for(i=1;i<=7;i=i+1)begin
        mass_y=z;
        orig=150*z+40*((z+k-1)/k);
        t=(orig+150*i+39)/(150*i+40);
        m=(orig-40*t)/150;
        expected=150*m+40*((m+i-1)/i);
        """+extract(p,"g=15")+extract(p,"turn=")+extract(p,"n=((")+"""
        if(g*10!==orig || t!==turn || m!==n || (15*n+4*((n+i-1)/i))*10!==expected)
          $fatal(1,"mass");
      end
      $display("PASS");$finish;
    end endmodule
    """
    (tmp/"check.sv").write_text(src)
    subprocess.run(["iverilog","-g2012","-o","checks","check.sv"],cwd=tmp,check=True)
    out=subprocess.check_output(["vvp","checks"],cwd=tmp,text=True)
    need("PASS" in out,"RTL")
    # Only slots below the row count can be selected. Height zero has none.
    single=sum(range(512))
    for h in range(1,512):
        for index in range(h):need(divmod(index,h)==(0,index),"single width")
    return dict(bill=511*1030,residue=511*767,waits=7*301*6,owners=8*2049,
                digits=8192*7,mass=512*7*7,single_width=single)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as t:rows=check(Path(t))
    print("PASS",rows)
    with open(sys.argv[1],"x") as f:json.dump(rows,f,indent=1)
