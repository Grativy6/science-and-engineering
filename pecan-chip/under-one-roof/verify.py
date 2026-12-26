"""Bounded replay. Run python -B verify.py in this directory."""
from itertools import product
from collections import Counter
from household import (EMPTY,READY,RETIRED,GRANT,REVOKE,REPLACE,SERVE,LIMIT,
                       record,decode,decide,Move,Banks,atomic)
from ports import audit


def need(ok,msg):
    if not ok:raise ArithmeticError(msg)


def expected(cells,revision,cursor,mask):
    # Independent tuple specification. Minimize circular distance, then color.
    options=[]
    for index,status in enumerate(cells):
        physical=index+8 if revision and index<2 else index
        if status==READY and mask>>physical&1:
            options.append(((index//2-cursor)%4,index%2,index,physical))
    if not options:return (cells,revision,cursor),-1
    _,_,i,p=min(options)
    out=cells[:i]+(RETIRED,)+cells[i+1:]
    return (out,revision,(i//2+1)%4),p


def grant_spec(c,v,t,op,port):
    b=list(c)
    if op==REPLACE:
        if not v:b[:2]=[0,0]
        return tuple(b),1,t
    for i,cell in enumerate(c):
        source=(i+8 if v and i<2 else i)
        if port==source and (op,cell) in ((GRANT,0),(REVOKE,1)):b[i]+=1
    return tuple(b),v,t


def compare():
    count=represented=panels=changes=0
    representatives={}
    for word in range(LIMIT):
        c,v,t=decode(word)
        need(record(c,v,t)==word,"packing")
        live=sum(1<<(i+8 if v and i<2 else i) for i,d in enumerate(c) if d==1)
        # Only the bits in 'live' can be tested by the service path. Check
        # both extremes for all remaining bits, plus count every completion.
        mask=live
        while True:
            which=decide(word,mask)
            want,port=expected(c,v,t,mask)
            need(which.winner==port and decode(which.word)==want,"isolation or order")
            need(which==decide(word,mask|(1023^live)),"ignored lanes")
            if port>=0:
                changes+=1
                representatives.setdefault(("lamp",port), (word,which))
            count+=1
            represented+=1<<(10-live.bit_count())
            if not mask:break
            mask=(mask-1)&live
        need(decide(word,1023,paused=True)==Move(word),"pause")
        for op in (GRANT,REVOKE,REPLACE):
            # All invalid 4-bit targets 10..15 have the same membership test.
            for port in (range(11) if op!=REPLACE else (15,)):
                m=decide(word,1023,op,port)
                need(m.winner<0 and decode(m.word)==grant_spec(c,v,t,op,port),"panel")
                if m.word!=word: representatives.setdefault((op,port),(word,m))
                panels+=1
    need(count==524288 and represented==LIMIT*1024 and panels==LIMIT*23,"enumeration")
    need(len(representatives)==31,"all ports and commands")
    print("PASS",LIMIT,"records,",count,"service classes,",2*count,"service calls,",
          represented,"represented mask cases,",panels,"panel cases.")
    print("PASS",changes,"winning classes. No change to a nonwinning permission.")
    return list(representatives.values())


def recovery(vectors):
    count=0
    for old,m in vectors:
        need(atomic(old,m,"old")== (old,-1) and atomic(old,m,"new")== (m.word,-1),"word")
        for initial in (Banks(old,65535,255),Banks(65535,old,0)):
            for cut,byte in product(("low","high","selector"),range(256)):
                after,p=initial.program(m,cut,byte)
                want=m.word if cut=="selector" and (byte==0)!=(initial.s==0) else old
                need(after.read()==want and p==-1,"torn state")
                count+=1
            quiet,_=initial.program(m,"spent")
            image,p=initial.program(m)
            need(quiet==image and image.read()==m.word and p==m.winner,"publication")
    for invalid in range(LIMIT,1<<16):
        try:decode(invalid)
        except ValueError:continue
        raise ArithmeticError("invalid word")
    print("PASS",count,"byte cuts on",len(vectors),"representative updates and",65536-LIMIT,"invalid words.")


def races():
    # Exhaust all active contenders and cursor positions on a fully armed
    # journal. Quiet or disabled pairs cannot affect the order.
    total=worst=longest=0
    for v,t,local in product(range(2),range(4),range(1,256)):
        x=record((1,)*8,v,t)
        mask=(local&252)|((local&3)<<(8*v))
        used=set()
        turns={}
        for clock in range(1,local.bit_count()+1):
            x,p=decide(x,mask)
            need(p>=0 and p not in used and (mask>>p)&1,"double or unauthorized start")
            used.add(p)
            turns.setdefault((p//2)%4,clock)
            longest=max(longest,clock)
        need(decide(x,mask)==Move(x),"replay")
        worst=max(worst,max(turns.values()))
        total+=1
    need(worst==4 and longest==8 and total==2040,"turn bound")
    print("PASS",total,"fixed races. Last first turn",worst,"last individual request",longest)
    # The smallest confused check accepts Juniper/amber because there is
    # SOME amber grant and Juniper holds SOME grant. Never join those facts.
    x=record((1,0,0,1,0,0,0,0))
    c,_,_=decode(x)
    loose=(1 in c[2:4] and 1 in c[::2])
    need(loose and decide(x,4)==Move(x),"negative control")
    y=decide(x,0,REPLACE).word
    need(decide(y,1)==Move(y) and decide(y,8).winner==3,"old session or neighbor")
    z=decide(y,0,GRANT,8).word
    need(decide(z,1)==Move(z) and decide(z,256).winner==8,"binding")
    print("PASS crossed pair, Cinder reassignment and neighbor retention.")


if __name__=="__main__":
    audit()
    recovery(compare())
    races()
