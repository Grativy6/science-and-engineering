"""Lower bounds for the current scanner and exact frequency break-even ratios."""
from pathlib import Path
from fractions import Fraction
import json,sys


def check(ok,label):
    if not ok:raise ValueError(label)


def run(order,choices,timing):
    out=[]
    for i,bits in enumerate((32,33)):
        single,dual=timing[2*i:2*i+2]
        paths=order[i]["paths"]
        lengths=[sum(v["runs"]) for v in paths]
        check(len(lengths)==16 and all(len(v["runs"])==3 for v in paths),"geometry")
        # Even fractional placement, rounded up. Charge no time to
        # recognition, marker handling, replay, division, or permission.
        equal_floor=max((n+2)//3 for n in lengths)
        # If 32 markers can move between original doors, every door
        # still needs at least ceil(n/1023) consecutive pieces.
        needed=sum((n+1022)//1023-1 for n in lengths)
        best=choices[i]["options"][1]
        check([max(v["runs"]) for v in paths]==best["work"],"partition")
        longest=max(lengths)
        peak=max(best["work"])
        rest=single["reply"]-peak
        check(equal_floor>1023 and needed>32,"single-edge obstruction")
        check(single["private_steps"]==dual["private_steps"],"work")
        # Compare time between launch and reply rising edges, so there
        # are N-1 complete periods when launch counts as edge one.
        f=Fraction(dual["reply"]-1,single["reply"]-1)
        record=dict(bits=bits,total=sum(lengths),longest=longest,ideal_floor=equal_floor,
                    min_markers_ignore_all_other_cost=needed,reserved_markers=32,
                    peak=peak,fixed=rest,room_for_scan=1023-rest,
                    break_even=[f.numerator,f.denominator])
        print("PASS",record)
        out.append(record)
    return out


if __name__=="__main__":
    rows=run(*(json.loads(Path(p).read_bytes()) for p in sys.argv[1:4]))
    if len(sys.argv)==5:
        with Path(sys.argv[4]).open("x") as f:json.dump(rows,f,indent=1)
