"""Validate public signals, check the offline page and optionally re-clock the circuits."""
import argparse,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent

def check(ok,what):
    if not ok:raise ArithmeticError(what)

def verify(data):
    s=data["span"];c=data["seams"]
    check(s["counts"]==[983040,65535,983025,983040,983040,54198136],"span")
    check([r[0] for r in s["records"]]==list(range(1,33))+[983039,983040],"witnesses")
    for n,g,k,w,tag in s["records"]:
        check(15*g+k==n and tag==(g<<21)+0xa20+k and
              w==0x1420+2*(15-k if g%2 else k),"number")
    check(c["counts"]==[2912,2912,2304,38,224],"cuts")
    check(c["comparison"]==[[0,2593,2099745,0,1],[1,2593,2099745,1,0]],"counterexample")
    check(len(c["cuts"])==len(c["boots"])==344,"visible histories")
    for i,(p,b) in enumerate(zip(c["cuts"],c["boots"])):
        h,t=divmod(i,43);k,m=divmod(h,2)
        gen=[0,1,32767,65534][k]+(t>=2)
        slot=15 if t<2 else int(t>=5)
        check(p==[k,m,t,gen,0x1420+2*(15-slot if gen%2 else slot),0x1420+slot*2,
            int(7<=t<35),int(m and t>=38),int(t>=2),int(t>=5)],"pins")
        check(b==[k,m,t,1+int(t>=5),1,1],"recovery")
    check([q["outcome"] for q in data["proof"]]==["no counterexample"]*2+["display reachable"],"SAT")
    return data


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock",action="store_true",help="Requires Verilator, Icarus Verilog and Yosys")
    args=parser.parse_args()
    records=json.loads((HERE/"signals.json").read_bytes())
    verify(records)
    page=(HERE/"The-Sixteenth-Turn.html").read_text(encoding="utf8")
    check(json.loads(re.search("const data=(.+?);",page).group(1))==records,"viewer")
    print("PASS stored summary, 344 cut and recovery pairs and both label controls")
    if args.clock:
        from record import generate
        observed=generate()
        verify(observed)
        check(observed==records,"fresh execution differs from the release")
        print("PASS fresh RTL, every stored sample and solver result matched")
