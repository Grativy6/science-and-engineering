"""One Blink Between Two. A serialized gate for the nine Still Cinder? records.

All command IDs are supplied through independently qualified ports. The host
cannot choose an ID or set a qualification bit. See README.md for the boundary.
"""
from pathlib import Path
from typing import NamedTuple
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"still-cinder"))
from lineage import ORDER, load, validate, need
from port import read_sessions, attested

EMPTY,ARMED,SPENT=range(3)
LEFT,RIGHT=1,2
NONE=-1


def enrollment():
    pins,steps=load()
    rows=validate(pins,steps)
    anchors,packets=read_sessions()
    ids=[]
    for i,p in enumerate(ORDER):
        sid=attested(pins,steps,anchors,p,packets[p])
        need(sid==steps[p]["stamp_id"],"slot mapping")
        ids.append(int(sid.split(":")[-1],16))
        if p:
            need(rows[p]["parent"]==steps[p[:-1]]["stamp_id"],"parent")
            need(ORDER.index(p[:-1])<i,"forward only")
    need(len(ids)==len(set(ids))==9 and 0 not in ids,"ID table")
    for a,b in (("AB","BA"),("ABA","BAA")):
        need(rows[a]["after"]==rows[b]["after"],"weight twins")
    return ids,rows


class Command(NamedTuple):
    stop:bool=False
    advance:int=NONE
    grant:int=NONE
    left:int=NONE
    right:int=NONE


class Change(NamedTuple):
    old:int
    new:int
    winner:int
    kind:str


def decide(code,c):
    """Case order is stop, valid child, grant, left match, right match."""
    if not 0<=code<27: return None
    head,status=divmod(code,3)
    if c.stop:
        return Change(code,code+1,0,"retire") if status==ARMED else None
    if 0<c.advance<len(ORDER) and ORDER[c.advance][:-1]==ORDER[head]:
        return Change(code,3*c.advance,0,"adopt")
    if c.grant==head and status==EMPTY:
        return Change(code,code+1,0,"grant")
    if status==ARMED:
        if c.left==head: return Change(code,code+1,LEFT,"claim")
        if c.right==head:return Change(code,code+1,RIGHT,"claim")
    return None


class Image(NamedTuple):
    a:int=0
    b:int=255
    selector:int=255

    def read(self):
        value=self.b if self.selector==0 else self.a
        return value if 0<=value<27 else None

    def stage(self,value):
        return self._replace(a=value) if self.selector==0 else self._replace(b=value)


def update(image,change,when="complete",raw=255):
    """One of the dual-bank cut points. Return surviving bytes and newly started lane."""
    need(image.read()==change.old and 0<=raw<=255,"address or byte")
    if when=="before": return image,0
    if when=="data": return image.stage(raw),0
    proposed=image.stage(change.new)
    if when=="readback":return proposed,0
    if when=="selector":return proposed._replace(selector=raw),0
    committed=proposed._replace(selector=255 if image.selector==0 else 0)
    need(committed.read()==change.new,"readback")
    if when in ("verify","permit","stop"):return committed,0
    need(when=="complete","phase")
    return committed,change.winner


def atomic(code,change,when="complete"):
    need(change.old==code,"old code")
    if when in ("before","old"):return code,0
    if when in ("new","verify","permit","stop"):return change.new,0
    need(when=="complete","phase")
    return change.new,change.winner


def transitions():
    for i,p in enumerate(ORDER):
        for n in range(3):
            x=3*i+n
            for k,path in enumerate(ORDER[1:],1):
                if path[:-1]==p:yield Change(x,3*k,0,"adopt")
        yield Change(3*i,3*i+1,0,"grant")
        for who in (LEFT,RIGHT):yield Change(3*i+1,3*i+2,who,"claim")
        yield Change(3*i+1,3*i+2,0,"retire")


def rom(ids):
    # Full 256-bit stamp-body IDs, not a digest of the network weights.
    lines=["// Derived from the frozen, checked Still Cinder? enrollment.",
           "function automatic [3:0] slot(input [255:0] handle);","    case(handle)"]
    for i,(p,handle) in enumerate(zip(ORDER,ids)):
        lines.append(f"        256'h{handle:064x}: slot = 4'd{i}; // {p or 'root'}")
    lines.extend(["        default: slot = 4'd15;","    endcase","endfunction",
                  "function automatic [3:0] parent(input [3:0] child);","    case(child)"])
    for i,p in enumerate(ORDER[1:],1):
        lines.append(f"        4'd{i}: parent = 4'd{ORDER.index(p[:-1])};")
    return "\n".join(lines+["        default: parent = 4'd15;","    endcase","endfunction",""])


if __name__=="__main__":
    ids,_=enrollment()
    dest=HERE/"roster.svh"
    if sys.argv[1:]==["--initialize"]:
        with dest.open("x",encoding="ascii",newline="\n") as f: f.write(rom(ids))
    need(dest.read_text(encoding="ascii")==rom(ids),"roster must match approved enrollment")
    print("PASS nine proposal and request bindings, full roster and parent map.")
    for n,p in enumerate(ORDER): print(n,p or "root",f"{ids[n]:064x}"[:12],3*n,3*n+1,3*n+2)
