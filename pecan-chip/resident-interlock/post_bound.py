"""Execute every reachability prefix, cut image and separating suffix on the timer RTL."""
from post_price import lower
from post_root import HERE,sha,execute,save,need
from pathlib import Path
import tempfile,sys
def program():
    bound=lower()
    head="""module timer_walk;
    reg clk,connected,window,busy,launch,arm_key,notice;
    reg [1:0] recipient,source,target,permits;
    wire [1:0] report=0;
    wire reported_notice=0;
    wire [1:0] ticket,other;wire [2:0] situation,refstate;
    post_permission dut(.*);
    post_permission #(.STYLE(1)) independent(.ticket(other),.situation(refstate),.*);
    task automatic letter(input integer operation);
        begin
            connected=operation!=0;
            window=operation>0 && operation<5;busy=0;launch=operation>=5;
            recipient=operation==6?2:1;arm_key=operation==3||operation==4;
            source=1;target=operation==4?2:1;permits=3;notice=operation==2;
            #2;clk=1;#2;clk=0;#2;
            if(situation!==refstate || ticket!==other)$fatal(1,"latch");
        end
    endtask
    reg a,b;
    initial begin
        clk=0;
"""
    lines=[head]
    def send(w):lines.extend(f"        letter({1+'lhabAB'.index(c)});" for c in w)
    for j,w in bound["paths"].items():
        for mark,mask in (("a",2),("b",1)):
            lines.append("        letter(0);");send(w)
            lines.append(f"""        if(situation!=={j})$fatal(1,"state");
        permits={mask};#1;permits=3;#1;
        if(situation!=={bound['withdraw_'+mark][int(j)]} || situation!==refstate)$fatal(1,"async");
        $display("cut {j} {mark} %0d",situation);""")
    for name,suffix in bound["pairs"].items():
        for key,dst in zip(name.split("/"),"ab"):
            lines.append("        letter(0);");send(bound["paths"][key]+suffix)
            lines.append(f"        {dst}=|ticket;")
        lines.append(f'        if(a===b)$fatal(1,"same");$display("pair {name} {suffix} %0d %0d",a,b);')
    return "\n".join(lines)+"""
        $display("PASS 28 pairs 16 independent clears");$finish;
    end
endmodule
"""
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="distinguish-") as wd:
        d=Path(wd);(d/"walk.sv").write_text(program());(d/"post.sv").write_bytes((HERE/"post.sv").read_bytes())
        execute(d,"iverilog","-g2012","-s","timer_walk","-o","sim","post.sv","walk.sv")
        log=execute(d,"vvp","sim")
        need("PASS 28" in log,log[-500:])
        (out/"witnesses.txt").write_text(log)
        save(out/"certificate.json",dict(walk=sha(d/"walk.sv"),timer=sha(d/"post.sv"),bound=lower()))
        print(log[-260:])
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
