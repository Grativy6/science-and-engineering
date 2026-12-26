"""Under One Roof. A finite, serialized household owner.

The input bits are verified offers, never untrusted host-controlled names.
The roster and human panel are separate trust inputs. No hardware access.
"""
from typing import NamedTuple

AGENTS=("Cinder AB","Juniper","Hazel","Pip","Cinder BA")
LAMPS=("amber","blue")
N=3**8
LIMIT=8*N
EMPTY,READY,RETIRED=range(3)
SERVE,GRANT,REVOKE,REPLACE=range(4)


class Move(NamedTuple):
    word:int
    winner:int=-1   # physical request port 0..9, or no effect


def record(values,revision=0,cursor=0):
    if (len(values)!=8 or any(d not in (0,1,2) for d in values) or
        revision not in (0,1) or cursor not in range(4)):
        raise ValueError("invalid record")
    return 8*sum(d*3**i for i,d in enumerate(values))+4*revision+cursor


def decode(word):
    if type(word) is not int or not 0<=word<LIMIT: raise ValueError("hold dark")
    values=tuple(word//(8*3**i)%3 for i in range(8))
    return values,(word>>2)&1,word&3


def ports(revision):
    return (8*revision,8*revision+1,2,3,4,5,6,7)


def decide(word,requests=0,op=SERVE,target=15,paused=False):
    cells,rev,cursor=decode(word)
    if not 0<=requests<1024:raise ValueError("offers")
    current=ports(rev)
    if paused and op!=REVOKE:return Move(word)
    if op==REPLACE:
        # One-way independent reassignment. No reuse of old keys or grants.
        if rev:return Move(word)
        return Move(record((0,0)+cells[2:],1,cursor))
    if op in (GRANT,REVOKE):
        want=EMPTY if op==GRANT else READY
        if target in current and cells[current.index(target)]==want:
            return Move(word+8*3**current.index(target))
        return Move(word)
    if op!=SERVE:raise ValueError("command")
    for offset in range(4):
        seat=(cursor+offset)%4
        for lamp in range(2):
            i=2*seat+lamp
            if cells[i]==READY and requests&(1<<current[i]):
                return Move((word&~3)+8*3**i+(seat+1)%4,current[i])
    return Move(word)


class Banks(NamedTuple):
    a:int=0
    b:int=65535
    s:int=255

    def read(self):
        w=self.b if self.s==0 else self.a
        decode(w)
        return w

    def program(self,m,cut="normal",byte=255):
        old=self.read()
        if old==m.word or cut=="before":return self,-1
        if not 0<=byte<256:raise ValueError("byte")
        draft=m.word
        prev=self.a if self.s==0 else self.b
        if cut=="low": draft=(prev&0xff00)|byte
        if cut=="high":draft=(byte<<8)|(m.word&255)
        out=self._replace(a=draft) if self.s==0 else self._replace(b=draft)
        if cut in ("low","high","checked"):return out,-1
        if cut=="selector":return out._replace(s=byte),-1
        if cut not in ("spent","normal","paused"):raise ValueError("cut phase")
        out=out._replace(s=255 if self.s==0 else 0)
        return out,m.winner if cut=="normal" else -1


def atomic(old,m,cut="normal"):
    if cut in ("before","old"):return old,-1
    if cut in ("new","spent","paused"):return m.word,-1
    if cut=="normal":return m
    raise ValueError("word event")


if __name__=="__main__":
    x=decide(0,op=GRANT,target=0).word
    x=decide(x,op=GRANT,target=3).word
    print("Cinder amber, Juniper blue. Juniper asks for amber:",decide(x,1<<2))
    x=record([1]*8)
    print("Starting word",hex(x))
    for _ in range(8):
        x,p=decide(x,1023)
        print(f"{x:04X}",AGENTS[p//2],LAMPS[p%2])
