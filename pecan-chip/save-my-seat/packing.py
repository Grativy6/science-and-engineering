"""Optional 64-bit packing, independent of the four-word RTL.
Assumes one indivisible commit of the entire packed record.
"""
from itertools import product
from reader import ASK,PAIR,RENEW,RETIRE,REMOVE,Word,unpack,active,plan

RADIX=43261
BOUND=4*RADIX**4


def rank(w):
    if not w.valid(): raise ValueError("invalid seat")
    if w.epoch==0:return 0
    row=0 if w.slot==0 else 1+(w.slot-1)*961+w.blue*31+w.amber
    return 1+(w.epoch-1)*2884+row


def restore(i):
    if not 0<=i<RADIX:raise ValueError("seat rank")
    if i==0:return Word()
    e,j=divmod(i-1,2884)
    if j==0:return Word(e+1)
    m,d=divmod(j-1,961)
    b,a=divmod(d,31)
    return Word(e+1,m+1,a,b)


def pack(words,turn):
    if len(words)!=4 or not 0<=turn<4:raise ValueError("house")
    return 4*sum(rank(w)*RADIX**i for i,w in enumerate(words))+turn


def read_home(x):
    if not 0<=x<BOUND:raise ValueError("hold")
    n,t=divmod(x,4)
    return [restore(n//RADIX**i%RADIX) for i in range(4)],t


def dispatch(x,tags):
    seats,cursor=read_home(x)
    for j in range(4):
        i=(cursor+j)%4
        for l in (0,1):
            tag=active(i,seats[i],l)
            if tag is not None and tag in tags:
                seats[i],spend=plan(i,seats[i],ASK,l,offer=tag)
                if not spend:raise ArithmeticError("order")
                return pack(seats,(i+1)%4),tag
    return x,None


def check():
    valid=[unpack(x) for x in range(65536) if unpack(x).valid()]
    # Establish reachability without iterating the four-seat Cartesian product.
    seen={Word()}
    todo=[Word()]
    while todo:
        w=todo.pop()
        for op,l,m in [(PAIR,0,i) for i in (1,2,3)]+[(REMOVE,0,0),(RENEW,0,0),
                         (RENEW,1,0),(RETIRE,0,0),(RETIRE,1,0)]:
            new,_=plan(0,w,op,l,m)
            if new not in seen:
                seen.add(new)
                todo.append(new)
    if set(valid)!=seen or len(seen)!=RADIX:raise ArithmeticError("reachable records")
    for i,w in enumerate(valid):
        if rank(w)!=i or restore(i)!=w:raise ArithmeticError("bijection")
    if BOUND>2**64 or pack([restore(RADIX-1)]*4,3)!=BOUND-1:
        raise ArithmeticError("fit")
    for x in [0,1,BOUND-2,BOUND-1,4*RADIX**2-1]:
        if pack(*read_home(x))!=x:raise ArithmeticError("round trip")
    count=0
    for t,mask in product(range(4),range(1,256)):
        seats=[Word(1,1,1,1)]*4
        x=pack(seats,t)
        pending={active(i//2,seats[i//2],i%2) for i in range(8) if mask>>i&1}
        last=t
        for _ in range(len(pending)):
            winner=min(pending,key=lambda r:((r.seat-last)%4,r.lamp))
            x,got=dispatch(x,pending)
            if got!=winner:raise ArithmeticError("cursor")
            last=(winner.seat+1)%4
            pending.remove(winner)
        if dispatch(x,{active(i//2,seats[i//2],i%2) for i in range(8) if mask>>i&1})!=(x,None):
            raise ArithmeticError("replay")
        count+=1
    print("PASS",len(seen),"reachable seat records and reversible ranks.")
    print("PASS",BOUND,"encodings fit in 64 bits including the rotating pointer.")
    print("PASS",count,"nonempty packed household races with delayed repeats.")


if __name__=="__main__":
    check()
