"""Shared local job bench and a finite bound for independent async clears."""
from hold_root import HERE,ROOT as BEFORE,setup as parent_setup,emit as parent_emit,change,sha,save,pins,need,execute
from pathlib import Path
import itertools,sys,tempfile
ROOT=BEFORE.parent/"labels-01"
NAMES=("local","packed","broad","fixed","helper","back")
def setup(d,extras=()):
    return parent_setup(d,[HERE/"job.sv",*extras])+["job.sv"]
def emit(d):
    (d/"job.sv").write_bytes((HERE/"job.sv").read_bytes())
    return parent_emit(d)+["job.sv"]
def lower():
    # A direct asynchronous event may hold, force 0 or force 1 for
    # each stored bit. No state-dependent pulse generator or extra port.
    # Order of states: cold, ready, assigned mip, assigned tav.
    def possible(states,n):
        def transform(state,pattern):
            return sum((state>>i&1 if x==2 else x)<<i for i,x in enumerate(pattern))
        r=[]
        for index in (2,3):
            good=[]
            for op in itertools.product(range(3),repeat=n):
                if all(transform(a,op)==states[j if j==5-index else 0] for j,a in enumerate(states)):
                    good.append(list(op))
            r.append(good)
        return r
    two=[p for p in itertools.permutations(range(4)) if all(possible(p,2))]
    three=possible((0,4,1,2),3)
    need(not two and all(three),"clear bound")
    need([0,2,0] in three[0] and [2,0,0] in three[1],"construction")
    return dict(two_checked=24,two_solutions=len(two),three_states=[0,4,1,2],clears=three)
if __name__=="__main__":
    print(lower())
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);files=setup(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","job_gate","-o","trial",*files))
