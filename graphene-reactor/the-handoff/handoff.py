"""The Second Chair. Two-bank measurement checkpoint and cut experiment.

Run python -B handoff.py demo or python -B handoff.py check.
Keep the neighboring no-tables, one-clock and lights-out directories in place.
"""
from collections import Counter, deque
from fractions import Fraction as F
import json
import sys
from typing import NamedTuple

from pathlib import Path

labs=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(labs/x) for x in ("one-clock","no-tables","lights-out")]
from check_arithmetic import rows21
from check_one_clock import response, require
import lights_out as link

STEPS = 22
MAX = 220
FIRST = 1153926
SECOND = 5432410


class Work(NamedTuple):
    last: int = 0      # 0 blank. Otherwise one plus the two-bit Lights Out receipt.
    attempt: int = 0   # toggles on first-sample acceptance, even if later cancelled
    slot: int = 0      # 0 ready or 1..21 waiting for the second tick

    def code(self):
        require(0 <= self.last <= 4 and self.attempt in (0,1) and
                0 <= self.slot < STEPS, "invalid fields")
        return (2*self.last+self.attempt)*STEPS+self.slot

    def label(self):
        return link.tag(self.last-1 if self.last else None)


def unpack(code):
    if not 0 <= code < MAX:
        raise ValueError("invalid selected byte; hold")
    pair,slot = divmod(code,STEPS)
    return Work(pair//2, pair%2, slot)


def group(i):
    if not 0 <= i < 1<<22:
        raise ValueError("22-bit first code required")
    return max(k for k,(left,_) in enumerate(rows21()) if left<=i)


def cutoff(g):
    return next(cut for k,(_,cut) in enumerate(rows21()) if k==g)


def begin(current,tag,i,*,synced):
    # 'synced' is the ready output of the local receipt engine only.
    if current.slot or not synced or tag != 1-current.attempt:
        return None
    return Work(current.last,tag,group(i)+1)


def end(current,tag,j=None):
    if not current.slot or tag!=current.attempt:
        return None
    if j is None:  # explicit gap after the source has drained the old attempt
        return Work(current.last,tag,0)
    if not 0 <= j < 1<<23:
        raise ValueError("23-bit second code required")
    verdict=int(j >= cutoff(current.slot-1))
    old=current.last-1
    turn=1 if not current.last else 1-(old>>1)
    return Work(1+2*turn+verdict,tag,0)


class Banks(NamedTuple):
    A: int = 0
    B: int = 255
    selector: int = 255

    def active(self):
        return int(self.selector==0)

    def recover(self):
        return unpack(self[self.active()])

    def stage(self,data):
        require(0<=data<=255,"payload byte")
        return Banks(data,self.B,self.selector) if self.active() else Banks(self.A,data,self.selector)

    def switch(self,survivor=None):
        if survivor is None:
            survivor=255 if self.active() else 0
        require(0<=survivor<=255,"selector byte")
        return self._replace(selector=survivor)


def save(bank,goal,cut=None,raw=None):
    """One update. The only fault point with data is the current program."""
    require(goal is not None,"rejected request")
    if cut=="before":
        return bank
    if cut=="data":
        return bank.stage(raw)
    staged=bank.stage(goal.code())
    require(staged[1-staged.active()]==goal.code(),"verify inactive")
    if cut=="after-data":
        return staged
    if cut=="select":
        return staged.switch(raw)
    require(cut in (None,"after-select"),"unknown cut")
    done=staged.switch()
    require(done.recover()==goal,"verify publication")
    return done


def boot(bank):
    work=bank.recover()
    if work.slot:
        return "wait for second"
    return "sync receipt" if work.last else "ready"


def replay(work,receiver,lose_reply=False):
    """Adapt the last field to the established link; never rewrite the source."""
    require(work.last and not work.slot,"sync only after a completed attempt")
    state=link.Link(link.encode(work.last-1),receiver,link.SEND,link.BOOT)
    accepts=0
    for _ in range(24):
        if state.left==state.right==link.IDLE:
            return state.rx,accepts
        if state.right==link.ACK and lose_reply:
            state=link.cut(state,"both")
            lose_reply=False
        before=link.view(state.rx)
        state=link.act(state,"tick")
        accepts+=int(link.view(state.rx)!=before)
    raise ArithmeticError("receipt synchronization stalled")


def next_goals(w):
    opposite=1-w.attempt
    if not w.slot:
        for k,(start,_) in enumerate(rows21()):
            require(begin(w,w.attempt,start,synced=True) is None,"replayed first")
            require(begin(w,opposite,start,synced=False) is None,"premature first")
            goal=begin(w,opposite,start,synced=True)
            require(goal==Work(w.last,opposite,k+1),"wrong first")
            yield "first",goal
        require(end(w,w.attempt,0) is None,"unpaired second")
    else:
        require(begin(w,opposite,0,synced=True) is None and
                end(w,opposite,0) is None and end(w,opposite) is None,"bad pairing")
        yield "gap",end(w,w.attempt)
        k=cutoff(w.slot-1)
        for label,j in (("M",k),("E",k-1)):
            if j>=0:
                goal=end(w,w.attempt,j)
                previous=link.encode(w.last-1) if w.last else 0
                require(goal==Work(1+link.next_record(previous,int(label=="M")),
                                   w.attempt,0),"wrong receipt")
                yield label,goal


def reachable_states():
    seen=set()
    todo=deque([Work()])
    while todo:
        w=todo.popleft()
        if w in seen:
            continue
        seen.add(w)
        todo.extend(v for _,v in next_goals(w))
    require(len(seen)==MAX,"state coverage")
    return sorted(seen)


def lost_sample():
    # Two legal histories have identical I but J differs by just one count.
    witnesses=[("M",".1438844",".078836241",".053","-.053"),
               ("E",".143884437514055",".08","-.053",".053")]
    for label,P,d,a,b in witnesses:
        period,delay=F(P),F(d)
        require(F(".1438844")<=period<=F(".1438886") and 0<=delay<=F(".08") and
                max(abs(F(a)),abs(F(b)))<=F(".053"),"inputs")
        outer=F(4 if label=="M" else 6,5)
        for t,noise,bits,target in [(1,a,22,FIRST),(2,b,23,SECOND-int(label=="E"))]:
            scaled=(response(t*period,delay,outer)+F(noise))*(1<<bits)
            require(target-F(1,2)<scaled<target+F(1,2),"counterexample")
    return witnesses


def check():
    states=reachable_states()
    for i in range(256):
        if i<MAX:
            require(unpack(i).code()==i,"codec")
        else:
            try:
                unpack(i)
            except ValueError:
                continue
            raise ArithmeticError("invalid image accepted")
    # All possible stale bank bytes, including a falsely plausible image.
    for stale in range(256):
        for b in (Banks(0,stale,255), Banks(stale,0,0)):
            require(b.recover()==Work(),"unselected data leaked")
    counts=Counter()
    publish=Counter()
    edges=set()
    cuts=0
    for w in states:
        if w.slot:require(boot(Banks(w.code(),255,1))=="wait for second","resume")
        for action,v in next_goals(w):
            counts[action]+=1
            edges.add((w.code(),v.code()))
            if action in ("M","E"):
                prior=link.encode(w.last-1) if w.last else 0
                rx,events=replay(v,prior,True)
                require(events==1 and link.view(rx)==v.last-1,"lost acknowledgment")
                require(replay(v,rx,True)==(rx,0),"duplicate acceptance")
                publish["results"]+=1
            elif action=="gap":
                require(v.last==w.last and not v.slot,"gap emitted a result")
                if v.last:
                    rx=link.encode(v.last-1)
                    require(replay(v,rx)==(rx,0),"gap replay")
            for pos in (0,1):
                # Other nonzero selector patterns act exactly like FF.
                old= Banks(w.code(),255,255) if not pos else Banks(255,w.code(),0)
                staged=save(old,v,"after-data")
                final=save(old,v)
                require(old.recover()==staged.recover()==w and final.recover()==v,"boundaries")
                require(staged[1-pos]==final[1-pos]==v.code(),"staged data")
                require(final.active()==1-pos, "missed swap")
                for raw in range(256):
                    torn=old.stage(raw)
                    require(torn[torn.active()]==w.code(),"payload tear")
                    switched=staged.switch(raw)
                    expected=v if int(raw==0)!=pos else w
                    require(switched[switched.active()]==expected.code(),"selector tear")
                    cuts+=2
    require(counts==dict(first=210,gap=210,M=210,E=200) and len(edges)==830,"edge census")
    require(cuts==830*2*2*256,"cut coverage")
    # Three disjoint edges are used by the two-address lower bound.
    w=Work()
    proof=[]
    for _ in range(3):
        u=begin(w,1-w.attempt,FIRST,synced=True)
        proof.append((w.code(),u.code()))
        w=end(u,u.attempt,SECOND)
    require(len({t for pair in proof for t in pair})==6,"matching")
    # An unselected byte can be well-formed and wrong. Flipping the
    # selector before durable verification can turn cancellation into M.
    staged=save(Banks(),begin(Work(),1,FIRST,synced=True))
    false_end=end(staged.recover(),1,SECOND)
    wrong=staged.stage(false_end.code()).switch()
    require(wrong.recover() not in (staged.recover(),end(staged.recover(),1)),"barrier")
    # A tag two attempts old will alias. It is not a freshness proof.
    first=staged.recover()
    newer=begin(end(first,1),0,FIRST,synced=True)
    require(end(newer,1,SECOND) is None,"one late")
    newest=begin(end(newer,0),1,FIRST,synced=True)
    require(end(newest,1,SECOND) is not None,"expected wrap alias")
    return dict(snapshot_count=len(states),categories=dict(counts),edges=len(edges),cut_cases=cuts,
                results_with_ack_loss=publish["results"],matching=proof,
                missed_second=lost_sample(),status="passed")


def demo():
    a=Banks()
    wait=begin(a.recover(),1,FIRST,synced=True)
    bank=save(a,wait)
    for label,code in [("fresh",a),("staged",save(a,wait,"after-data")),("saved I",bank)]:
        print(label,list(code),boot(code))
    for label,j in (("M",SECOND),("E",SECOND-1),("missed",None)):
        ready=save(bank,end(bank.recover(),1,j))
        print(label,j,list(ready),ready.recover().label(),boot(ready))
        if j is not None:
            print("accepts after lost reply:",replay(ready.recover(),0,True)[1])


if __name__=="__main__":
    if sys.argv[1:]==["check"]:
        print(json.dumps(check(),indent=2,sort_keys=True))
    else:
        demo()
