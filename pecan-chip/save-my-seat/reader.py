"""Save My Seat. Four stable addresses and a one-use reader for each lamp."""
from typing import NamedTuple

ASK,RENEW,RETIRE,PAIR,REMOVE=range(5)
LAMPS=("amber","blue")
OWNERS=("Sam","River","Lee","Jo")
NAMES=("Cinder","Juniper","Hazel","Pip")
VISITORS=("Aster","Iris","Reed","Fern")
# Independent enrollment table at the reader. Physical routing is not authority.
def agent(seat,slot):
    return (NAMES[seat] if slot in (1,2) else VISITORS[seat]) if slot else "Empty"


class Word(NamedTuple):
    epoch:int=0
    slot:int=0
    amber:int=0
    blue:int=0

    def code(self):
        return self.epoch*4096+self.slot*1024+32*self.blue+self.amber

    def valid(self):
        return (0<=self.epoch<=15 and 0<=self.slot<=3 and
                0<=self.amber<=30 and 0<=self.blue<=30 and
                (self.epoch>0 or self.slot==0) and
                (self.slot!=0 or (self.amber==0 and self.blue==0)))

    def digit(self,lamp):
        return (self.amber,self.blue)[lamp]

    def replace_digit(self,lamp,digit):
        return self._replace(blue=digit) if lamp else self._replace(amber=digit)


def unpack(w):
    if type(w) is not int or not 0<=w<65536: raise ValueError("not a word")
    return Word(w>>12,(w>>10)&3,w&31,(w>>5)&31)


class Tag(NamedTuple):
    seat:int
    slot:int
    epoch:int
    lamp:int
    grant:int


def active(seat,w,lamp):
    if not (w.valid() and w.slot and w.digit(lamp)%2):return None
    return Tag(seat,w.slot,w.epoch,lamp,(w.digit(lamp)+1)//2)


def plan(seat,w,op,lamp=0,slot=0,offer=None,*,paused=False):
    """Authenticated tag or trusted local command. A replacement is atomic."""
    if not w.valid(): raise ValueError("invalid persistent word: hold")
    if lamp not in (0,1) or seat not in range(4): raise ValueError("address")
    if paused and op not in (REMOVE,RETIRE):return w,False
    if op==REMOVE:return Word(w.epoch),False
    if op==PAIR:
        if slot not in (1,2,3):return w,False
        # On exhaustion the old slot is retired. There is no wrap to epoch 1.
        return (Word(w.epoch+1,slot) if w.epoch<15 else Word(15)),False
    if not w.slot:return w,False
    d=w.digit(lamp)
    if op==RENEW:
        # If at the last outstanding grant, close it and issue no new one.
        return w.replace_digit(lamp,min(30,d+1+(d%2))),False
    if op==RETIRE:return w.replace_digit(lamp,d+d%2),False
    if op==ASK:
        if offer is not None and active(seat,w,lamp)==offer:
            return w.replace_digit(lamp,d+1),True
        return w,False
    raise ValueError("unknown local command")


class Reader:
    """Atomic persistent words are modeled as a list. The test sees the output."""
    def __init__(self,words=None):
        self.words=list(words if words is not None else [0]*4)
        if len(self.words)!=4: raise ValueError("four seats")

    def word(self,s):
        return unpack(self.words[s])

    def commit(self,s,op,lamp=0,slot=0,offer=None,cut="complete",paused=False):
        if cut not in ("old","new","complete"):raise ValueError("cut")
        new,spending=plan(s,self.word(s),op,lamp,slot,offer,paused=paused)
        if cut!="old":self.words[s]=new.code()
        return spending and cut=="complete"

    def reboot(self):
        return Reader(tuple(self.words))


class RequestEdge:
    """Trusted input sampler separate from the message bus, one per lamp.
    The signal is a local output level, not an event label supplied by a host.
    A fresh challenge invalidates any sampled level. An exact duplicate
    challenge cannot create a second firing while high.
    """
    def __init__(self):
        self.reset()

    def reset(self):
        self.tag=None
        self.low_seen=False
        self.sent=False

    def open(self,tag):
        if tag==self.tag:return
        self.reset()
        self.tag=tag

    def sample(self,high):
        if not self.tag or self.sent:return None
        if not high:
            self.low_seen=True
        elif self.low_seen:
            self.sent=True
            return self.tag
        return None


if __name__=="__main__":
    r=Reader()
    r.commit(1,PAIR,slot=1)
    r.commit(1,RENEW)
    yesterday=active(1,r.word(1),0)
    r.commit(1,RENEW)
    today=active(1,r.word(1),0)
    for offer in (yesterday,today,today):
        print(offer,"start",r.commit(1,ASK,offer=offer),"journal",f"{r.words[1]:04X}")
        r=r.reboot()
