"""The Last Word. One interlock outside two replaceable reader modules.
Each call is a serialized command. Never reload a factory image on restart.
"""
from pathlib import Path
import sys
from typing import NamedTuple
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"save-my-seat"))
from reader import Word,Tag,plan,unpack,active,ASK,RENEW,RETIRE,PAIR,REMOVE,OWNERS

# River has one outstanding amber grant. Sam has already used amber.
# Lee uses a spare. Jo's blue grant is retired. All four use real seat encodings.
HOME=(0x1422,0x1421,0x2823,0x1441)
BLANK=(0,)*4
CLOSED=255


class Image(NamedTuple):
    fence:int=0
    a:tuple=HOME
    b:tuple=BLANK

    @property
    def generation(self):
        return self.fence//2

    @property
    def source(self):
        return self.generation%2

    @property
    def frozen(self):
        return self.fence%2==1

    def bank(self,i):
        return (self.a,self.b)[i]

    def authorized(self,port,generation):
        return (0<=self.fence<CLOSED and not self.frozen and
                port==self.source and generation==self.generation)

    def freeze(self,expected,*,idle=True,durable=True):
        # Independent panel command at an idle boundary. A locked generation
        # cannot wrap or be restored by copying either reader.
        if durable and idle and self.fence<254 and self.fence==2*expected:
            return self._replace(fence=self.fence+1)
        return self

    def stage(self,expected,seat,*,clear=False,readable=True,durable=True):
        if not (self.fence==2*expected+1<CLOSED and 0<=seat<4 and durable):
            return self
        if not clear and not readable:return self
        data=self.bank(self.source)[seat] if not clear else 0
        target=list(self.bank(1-self.source))
        target[seat]=data
        return self._replace(a=tuple(target)) if self.source else self._replace(b=tuple(target))

    def install(self,expected,*,directory_ok=True,readable=True,clear=False,durable=True):
        if not (self.fence==2*expected+1<CLOSED and durable and directory_ok):
            return self
        target=self.bank(1-self.source)
        if clear:
            # Independent panel's explicit cold-recovery command. No grants move.
            ok=target==BLANK
        else:
            ok=readable and self.a==self.b and all(unpack(w).valid() for w in target)
        return self._replace(fence=self.fence+1) if ok else self

    def transact(self,port,generation,seat,op,lamp=0,slot=0,offer=None,cut="complete"):
        if cut not in ("old","committed","complete"):raise ValueError("unknown cut")
        if not self.authorized(port,generation) or cut=="old":return self,False
        words=list(self.bank(port))
        if not 0<=seat<4 or not unpack(words[seat]).valid():return self,False
        new,emit=plan(seat,unpack(words[seat]),op,lamp,slot,offer)
        words[seat]=new.code()
        s=self._replace(b=tuple(words)) if port else self._replace(a=tuple(words))
        return s,emit and cut=="complete"


def relocate(s,*,clear=False):
    g=s.generation
    s=s.freeze(g)
    for i in range(4):s=s.stage(g,i,clear=clear,readable=not clear)
    return s.install(g,clear=clear,readable=not clear)


if __name__=="__main__":
    state=Image()
    tag=active(1,unpack(state.a[1]),0)
    for _ in range(3):
        print("Owner","AB"[state.source],"generation",state.generation,"words",
              " ".join(f"{v:04X}" for v in state.bank(state.source)))
        state=relocate(state)
    print("Original delayed packet accepted?",state.transact(0,0,1,ASK,offer=tag)[1])
