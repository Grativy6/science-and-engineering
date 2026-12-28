"""Compare everything supplied to the hypothetical observer, including timed recovery."""
from pathlib import Path
def require(ok,msg):
    if not ok:raise ValueError(msg)
def inspect(d):
    out={}
    for b in (32,33):
        rows={}
        for line in (d/f"{b}.txt").read_text().splitlines():
            length,saved,keep,truth,sent,w,a,*rest=line.split()
            k=int(length),int(keep),int(truth)
            require(k not in rows and len(rest)==8,"duplicate or incomplete")
            trace=[list(map(int,t.split(","))) for t in rest[:-1]]
            require(all(len(x)==4 for x in trace),"trace length")
            require(sent==str(int(k[2]==2)) and int(rest[-1])==(k[2] if k[1] else 8),"ground truth")
            require(int(w)==255 and int(a)==(k[2] if k[1] else 0),"retained inputs")
            rows[k]=dict(before="" if saved=="-" else saved,w=int(w),a=int(a),path=trace,receipt=int(rest[-1]))
        require(len(rows)==24,"coverage")
        out[b]={}
        for n in [0,1,4,16]:
            prior={rows[n,m,c]["before"] for c in (1,2,4) for m in (0,1)}
            require(len(prior)==1 and len(next(iter(prior)))==n,"unequal prefixes")
            for m in (0,1):
                trio=[rows[n,m,c] for c in (1,2,4)]
                require(len({str(v) for v in trio})==(3 if m else 1),"incorrect distinction")
                out[b][f"{n}-{m}"]=trio
    require(out[32]==out[33],"reader agreement")
    print("PASS 48 turns after identical prefixes. All 8 zero-bit trios coincide through 7 recovery samples. All 8 one-bit trios separate.")
    return out[32]
