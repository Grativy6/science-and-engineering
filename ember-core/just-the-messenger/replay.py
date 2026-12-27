"""Replay identical requests at the untrusted boundary and as fresh input."""
from common import copy,PORTS,call,main,frames,need

def test(tmp):
    files=copy(tmp,PORTS+["replay_tb.sv"])
    for frame,filename in zip(frames(),["quiet.mem","ask.mem"]):
        (tmp/filename).write_text("".join(f"{x:03x}\n" for x in frame),encoding="ascii")
    call(tmp,"iverilog","-g2012","-s","replay_tb","-o","replay",*files)
    trace=call(tmp,"vvp","replay")
    def rows(label):
        return [list(map(int,x.split()[1:])) for x in trace.splitlines() if x.startswith(label+" ")]
    results=rows("PASS");race=rows("RACE");cuts=rows("CUT")
    need(results==[[155*8,64,24,19,1000,500]],"coverage")
    need(race==[[0,0,1],[1,1,0]],"negative control")
    need(cuts==[[k,int(k>=19),int(k>=17),1+int(k>=19)] for k in range(24)],"power samples")
    print("PASS protected and bridged",race,"counts",results,flush=True)
    return dict(race=race,counts=results[0],cuts=cuts)

if __name__=="__main__":main(test)
