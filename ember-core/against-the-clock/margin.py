"""Hold-margin experiment. Same extra buffers on the common reset branch in all builds."""
from timing import time_net,require
import hashlib,sys,json
from pathlib import Path
def build(root,b,r):
    here=root/f"{b}x{r}-plain"
    initial=(here/"buffered.v").read_text()
    count=6
    src=r"\gate.awake "
    pin=".A("+src+")"
    require(initial.count(pin)==1 and "pad_stop" not in initial,"gate fanout root")
    data=initial
    new="".join("  wire pad_stop"+str(i)+";\n" for i in range(count))
    chain=""
    leaf=src
    for i in range(count):
        nxt="pad_stop"+str(i)
        chain+=f"  BUF_X1 pad_stop_buf{i} (.A({leaf}), .Z({nxt}));\n"
        leaf=nxt
    dest=data.replace(pin,".A("+leaf+")").replace("  wire ",new+"  wire ",1).replace("endmodule",chain+"endmodule")
    back=dest.replace(chain,"").replace(new,"").replace(".A("+leaf+")",pin)
    require(back==initial,"modification outside single root pin")
    net=here/"margin.v"
    net.write_text(dest)
    (here/"margin_change.json").write_text(json.dumps(dict(extra=count,signal="gate.awake",sha=hashlib.sha256(dest.encode()).hexdigest())))
    return net

def run(root,b,r):
    net=build(root,b,r)
    v=time_net(root,net,r,float(50*r),"margin",True,True,True)
    require(v["min"]["slack"]>0 and v["max"]["slack"]>0 and v["slew_fails"]==0,"clock guard not met")
    for name,f in (("bracket_fast",.99),("bracket_slow",1.01)):
        period=round(f*v["required"],6)
        o=time_net(root,net,r,period,name,False,False,True)
        expect=min(p["fraction"]*period-p["delay"] for p in v["paths"])
        require(abs(o["max"]["slack"]-expect)<.003 and (o["max"]["slack"]>0)==(f>1),"setup bracket")
        require(o["min"]["slack"]>0 and o["slew_fails"]==0,"hold or slew")
    time_net(root,net,r,float(50*r),"margin_pins",True,False,True,wire=False)
    print("PASS",b,r,"extra margin sweep")
if __name__=="__main__":
    run(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
