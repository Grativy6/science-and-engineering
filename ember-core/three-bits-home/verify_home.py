"""Recount the three lessons, two prefix controls and every packing outcome."""
import argparse,json,re,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(ok,msg):
    if not ok:raise ArithmeticError(msg)

def verify(data):
    ask=list(range(1,13))+[0];quiet=[13,0]
    runs=data["runs"]
    need(len(runs)==5,"trial count")
    def events(out,n,grant=True):
        return ([n+1,n+2,n+5] if grant else [n+1,0,0]) if out==ask else [0,0,0]
    for i,r in enumerate(runs):
        expected=[[19,20,17,19,26,1,102],[19,20,17,19,26,1,101],
                  [19,18,17,19,23,1,102],[101],[101]][i]
        need(r["mail"]==expected and r["local"]==([101] if i<3 else [20+i,101]),"inputs")
        reader=ask if i in (0,2) else quiet
        local=ask if i==3 else quiet
        need(r["reader"]==reader and r["actor"]==local,"outputs")
        a,b=r["clocks"]
        need(r["events"]==events(local,b)+events(reader,a)+events(local,b,False),"pulses")
        k=[6,6,5,0,0][i];saved=6 if k==6 else 0
        need(r["trace"]==[0,1,int(reader==ask),1,k,k,0,int(saved>0),saved,k,saved,k],"storage")
        need(len(r["readbacks"])==256,"full range")
        for n,word in enumerate(r["readbacks"]):
            for c,offset in ((saved,0),(k,11)):
                trays=(n+c-1)//c if c else 0
                extra=trays*c-n if c else 0
                need(((word>>offset)&2047)==trays+256*extra,"plan")
    need(runs[0]["readbacks"]==runs[1]["readbacks"],"equivalent headers")
    need(data["protocol"]=={"counts":[10000,2048,2048,672],"pulses":[[0,1,1],[1,0,0]]},"gate")
    p=data["proof"]
    need(p["cone"]==dict(outside=517,controls=17,cut=3,bypass=0,action=0),"dependencies")
    need([i["top"] for i in p["checks"]]==["rule_check","planner_check","same_lesson",
                   "witnessed_write","witnessed_write"],"solver query set")
    print("PASS three lessons, all packing values and two numeric prompt controls",flush=True)

def rebuild():
    import model,proof,protocol
    for component in (model,proof,protocol):
        need(Path(component.__file__).resolve().parent==HERE,"wrong module: "+component.__name__)
    cases=model.clock()
    with tempfile.TemporaryDirectory(prefix="trays-") as temp:
        tests=protocol.test(Path(temp),cases)
    with tempfile.TemporaryDirectory(prefix="trays-proof-") as temp:
        props=proof.prove(Path(temp))
    return dict(runs=cases,protocol=tests,proof=props)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clock",action="store_true",help="Rebuild and run Verilator, Icarus and Yosys")
    args=p.parse_args()
    expected=json.loads((HERE/"signals.json").read_bytes())
    verify(expected)
    html=(HERE/"Three-Bits-Home.html").read_text(encoding="utf8")
    need(json.loads(re.search("const results=(.+?);",html).group(1))==expected,"page")
    print("PASS offline viewer data",flush=True)
    if args.clock:
        actual=rebuild()
        verify(actual)
        need(actual==expected,"new observations differ")
        print("PASS every stored field reproduced")
