"""Pack a test stimulus into pins. The owner supplies persistent memory."""
from reference import *
import ctypes as C
from build_control import build
from functools import lru_cache
def cmd(*,reset=0,stop=0,request=0,job=0,panel=0,confirm=0,slot=0,value=0,rights=0,cap=0,stall=0,drop=0):
    fields=[(1,reset),(1,stop),(1,request),(3,job),(3,panel),(3,confirm),
            (4,slot),(10,value),(6,rights),(3,cap),(1,stall),(1,drop)]
    word=offset=0
    for width,n in fields:
        need(isinstance(n,int) and 0<=n<1<<width,"pin")
        word|=n<<offset;offset+=width
    return word
RESET=cmd(reset=1)

def issue(job):
    return cmd(request=1,job=job)
def accept(job):
    return cmd(panel=1,confirm=job)
def ask(job):
    return [issue(job),accept(job),0,0,0]
def edit(slot,mode,value=0,permissions=0,cap=0):
    return [cmd(panel=mode,slot=slot,value=value,rights=permissions,cap=cap),0,0,0]
def replace(i,v):
    return edit(i,3,value=v if i else 0,cap=v if not i else 0)
def policy(i,p):
    return edit(i,4,permissions=p)

@lru_cache()
def engine():
    fn=C.CDLL(str(build())).execute_steps
    fn.argtypes=[C.POINTER(C.c_uint16),C.POINTER(C.c_uint64),C.c_int,C.POINTER(C.c_uint64)]
    fn.restype=C.c_int
    return fn

def run(words,signals):
    need(len(words)==10 and all(0<=v<65536 for v in words),"words")
    stream=[RESET,0]+list(signals)
    n=len(stream)
    image=(C.c_uint16*10)(*words)
    out=(C.c_uint64*n)()
    rc=engine()(image,(C.c_uint64*n)(*stream),n,out)
    need(rc==0,("rtl",rc))
    return list(image),list(out)[2:]

def pulse(sample):
    return (sample>>40)&63
def unpack(sample):
    return ((sample>>20)&1048575,sample&1048575)
def emissions(out):
    return [(j,pulse(x),unpack(x)) for j,x in enumerate(out) if pulse(x)]
def summary(rows):
    return [dict(phase=(r>>52)&7,ready=(r>>46)&1,pending=(r>>47)&1,
                    name=(r>>49)&7,held=(r>>48)&1,write=(r>>55)&1,
                    ports=pulse(r),value=unpack(r)) for r in rows]
def checkout(words,job):
    after,pins=run(words,ask(job))
    need(after==words,"query changed a fact")
    expected_answer=expected(words,job)
    releases=emissions(pins)
    want=[] if expected_answer is None else [(3,1<<job,expected_answer)]
    need(releases==want,(words,job,want,releases))
    return None if not releases else releases[0][2]
