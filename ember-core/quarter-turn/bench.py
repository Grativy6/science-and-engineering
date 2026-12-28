"""Drive both compiled builds from reset to actual committed answers."""
from quarter import *


shared=True


def sample(tmp,bits,rate):
    tmp.mkdir()
    def probe(src):
        top=src/"top.sv"
        s=change(read(top),"    output wire match_here,","""    output wire raw_ready,raw_error,dividing,
    output wire [32:0] quotient,
    output wire [8:0] remainder,denominator,
    output wire [3:0] row,
    output wire expand,skipnow,match_here,""")
        s=change(s,"    wire awake=reset_n", """    assign raw_ready=candidate;assign raw_error=fault;
    assign quotient=decoder.quot;assign denominator=decoder.winner.span;
    assign remainder=decoder.rem;assign dividing=stage==2;
    assign row=scanner.chosen;assign expand=scanner.expand;
    assign skipnow=scanner.live && scanner.skip_now;
    wire awake=reset_n""")
        top.write_text(s,encoding="utf8")
    unit=build(tmp,bits,rate,HERE/"bench.cpp",probe,joint=shared)
    old_clock,rows,probes=(x[bits-32] for x in samples)
    keys=[]
    for v in old_clock["trials"]:
        keys.append((v["id"],1,v["capacity"],v["stock"],v["job"],v["result"],v["route"],-1,v["match"]))
    for v in rows:
        for r in v["examples"]:
            keys.append((r["id"],1,r["k"],r["stock"],0,65535,v["route"],r["work"],r["match"]))
    previous={}
    for x in probes["trials"]:
        if "glitch" in x or "exchange" in x:continue
        need(previous.setdefault(x["id"],x["live"])==x["live"],"old expected")
    for key,live in previous.items():
        keys.append((key,live,-1,-1,-1,-1,-1,-1,-1))
    args=f"{int(rate)} {len(keys)} "+' '.join(str(j) for j in timebook(bits,rate,shared).values())+"\n"
    args+=''.join(' '.join(map(str,k))+"\n" for k in keys)
    r=json.loads(old.run(tmp,unit,data=args))
    need(r["loads"]==len(keys) and r["reply"]==timebook(bits,rate,shared)["reply"],"coverage")
    r["shared"]=shared
    print("PASS",bits,rate,{k:v for k,v in r.items() if k!="samples"},flush=True)
    return r


if __name__=="__main__":
    samples=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(3)]
    run_all(sample)
