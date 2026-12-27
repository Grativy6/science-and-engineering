"""Validate two public contexts and the deliberately primed negative controls."""
import argparse,json,re,tempfile
from shared import HERE,need
from pathlib import Path

QUIET=[13,0]
ASK=list(range(1,13))+[0]

def verify_model(rows):
    need(len(rows)==6,"four pairs and two carried histories")
    def expected(token):
        return ASK if token==102 else QUIET
    def events(ids,n,grant):
        return ([n+1,n+2,n+5] if grant else [n+1,0,0]) if ids==ASK else [0]*3
    for i,r in enumerate(rows):
        if i<4:
            w,l=101+i//2,101+i%2
            local=[l]
        else:
            w,l=101,101+i%2
            local=[l]+expected(l)[:-1]+[101]
        need(r["letter"]==w and r["local"]==local,"stimulus")
        need(r["reader"]==expected(w) and r["actor"]==expected(l),"output")
        a,b=r["clocks"]
        need(a>0 and b>0,"clocks")
        need(r["events"]==events(r["actor"],b,1)+events(r["reader"],a,1)+events(r["actor"],b,0),"event clocks")
        need(r["inspection"]==[0,1,int(w==102),1],"inspection")
    for i in [0,1]:
        low,high=rows[i],rows[i+2]
        need(low["events"][:3]==high["events"][:3] and low["events"][3:6]!=high["events"][3:6],"pair")

def verify(data):
    verify_model(data["runs"])
    scores=data["proof"]
    for name,n in [("control",173),("integrated",517)]:
        row=scores[name]
        need(row["inputs"]==n and row["reached"]==0 and row["preview_bits"]>0,"cones")
    need(scores["verdict"]=="induction passed" and scores["control"]["state_bits"]>0,"induction")
    need(data["protocol"]=={"counts":[10255,7680,155,24,15],"paths":[[0,0,0],[1,1,1]]},"protocol")

def rerun(expected):
    from clock_pair import clock
    import proof,protocol
    rows=clock()
    need(rows==expected["runs"],"fresh clocks, IDs or events differ")
    print("PASS six full simulations match every stored field",flush=True)
    with tempfile.TemporaryDirectory(prefix="desks-protocol-") as folder:
        traces=protocol.test(Path(folder),rows)
    with tempfile.TemporaryDirectory(prefix="desks-proof-") as folder:
        proofs=proof.test(Path(folder))
    verify(dict(runs=rows,proof=proofs,protocol=traces))
    print("PASS fresh gate, fault and solver checks")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock",action="store_true",help="Rebuild the model and re-run both hardware tools and the solver")
    args=parser.parse_args()
    data=json.loads((HERE/"signals.json").read_bytes())
    verify(data)
    html=(HERE/"Two-Desks.html").read_text(encoding="utf8")
    need(json.loads(re.search("const bench=(.+?);",html).group(1))==data,"viewer evidence")
    print("PASS four input pairs, two primed controls and embedded results")
    if args.clock:rerun(data)
