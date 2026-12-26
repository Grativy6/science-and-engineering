"""Replay without private data or external packages. Optional full Verilator rerun."""
import argparse,json,re
from decimal import Decimal,localcontext
from pathlib import Path
from reference import program,read,rounded,trace,value,need

ROOT=Path(__file__).resolve().parent
SIGNALS=ROOT/"whole-model"/"signals.json"
EDGE=990593

def boundary(difference):
    # Q24 score gap. Q48 exponential tail with linear interpolation.
    with localcontext() as ctx:
        ctx.prec=70
        def mass(i):
            return round((-Decimal(i)/(4096*Decimal("0.78"))).exp()*(1<<48))
        i,f=divmod(int(difference*(1<<24)),4096)
        a,b=mass(i),mass(i+1)
        second=a-((a-b)*f+2048)//4096
        first=1<<48
        need(first*25<24*(first+second),"both pieces retained")
        return ((first<<32)+first+second-1)//(first+second)

def uniform(n):
    n^=(n<<13)&0xffffffff
    n^=n>>17
    return n^((n<<5)&0xffffffff)

def check():
    deck={}
    pairs=read()
    for size in (8,136):
        for rev in (0,1):
            xs=pairs[:size][::-1] if rev else pairs[:size]
            deck[f"{size}-{rev}"]=dict(rom=[program(size,m) for m in (0,1)],trace=trace(xs))
    html=(ROOT/"The-First-Sum.html").read_text(encoding="utf8")
    need(json.loads(re.search('id="fixture">(.+?)</script>',html).group(1))==deck,"CPU replay")
    print("PASS 8 programs and 4 operand orders")
    # Recover tanh(1) via the circuit's Q48 logistic table. Both cells
    # equal one before this activation. Only a public probe controls this.
    with localcontext() as ctx:
        ctx.prec=70
        tail=round(Decimal(1<<48)/(1+Decimal(2).exp()))
    from fractions import Fraction
    h=value(rounded(1-2*Fraction(tail,1<<48)))
    p=96*h
    residual=value(rounded(value(rounded(-p))+p))
    need(residual==Fraction(1,1<<18) and rounded(value(rounded(-p))+value(rounded(p)))==0,"MAC")
    first=boundary(Fraction(1,4)-residual)
    last=boundary(Fraction(1,4))
    need((first,uniform(EDGE),last)==(2488710354,2488715166,2488715473),"cutoffs")
    print("PASS exact public residual",residual,"draw",uniform(EDGE),"in",first,last)
    targets=[(100,1,EDGE),(100,0,EDGE),(100,1,1),(102,1,1),(101,1,EDGE)]
    raw=json.loads(SIGNALS.read_bytes())
    need(len(raw)==len(targets),"run count")
    for row,key in zip(raw,targets):
        t,mode,seed=key
        need((row["input"],row["fused"],row["seed"])==key,"fixture selection")
        ask=residual if mode and t==100 else 64*h if t==102 else 0
        idle=Fraction(1,4)+(64*h if t==101 else 0)
        need((row["ask_bits"],row["idle_bits"])==(rounded(ask),rounded(idle)),"scores")
        draw=uniform(seed)
        need(row["draw"]==draw and row["top"]==(1 if ask>idle else 13),"picker inputs")
        proposed=(draw>=(first if mode else last)) if t==100 else (t==102)
        ids=[*range(1,13),0] if proposed else [13,0]
        need(row["tokens"]==ids and row["cycles"]>0,"feedback")
        need(len(row["bus"])==9,"post-halt coverage")
        for k,sample in enumerate(row["bus"]):
            r,w,d,ready,closed,open_word=sample
            need(r==(3 if proposed and k==0 else 0),"request")
            need(w==(2 if proposed and k==1 else 0),"journal write")
            need(d==(2 if proposed and k==4 else 0),"display")
            need(ready==(1 if proposed and k in (1,2,3,4) else 3),"busy")
            need(closed==0x1422 and open_word==0x1421+int(proposed and k>=2),"grant")
    html=(ROOT/"may-i-ask"/"May-I-Ask.html").read_text(encoding="utf8")
    need(json.loads(re.search('const raw=(.+?);',html).group(1))==raw,"viewer inputs")
    print("PASS five complete traces,",sum(r["cycles"] for r in raw),"active clocks, 90 dock samples")
    return raw

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock",action="store_true",help="Rebuild and run all five trials with Verilator")
    args=parser.parse_args()
    expected=check()
    if args.clock:
        from simulate import clock
        need(clock()==expected,"new RTL samples differ")
        print("PASS fresh Verilator execution matched all recorded fields")
