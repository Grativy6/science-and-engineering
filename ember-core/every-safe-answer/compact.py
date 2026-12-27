"""Exact direct stock codec. Capacity zero is unused. No per-history tables."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"the-same-listener"))
from profiles import (EMPTY, WORDS, HOLD, MOVES, require, answer, translate, native,
                      compile_profile, record, positions, histories)

FIELDS=(1,2,3,4,4,5,5)
MODES=("residues","trays","mass","narrow")


def rows(p):
    return [(i,l,h) for i,(l,h) in enumerate(p[0],1) if (l,h)!=EMPTY]


def bounds(p):
    active=rows(p)
    return min(l for _,l,h in active),max(h for _,l,h in active)


def normalized(p):
    b,top=bounds(p)
    return translate(p,-b),b,top-b


def triangle(lo,hi):
    return hi*(hi+1)//2+lo


def unpack_pair(v):
    h=0
    while (h+1)*(h+2)//2<=v:h+=1
    return v-h*(h+1)//2,h


def encode_body(p):
    """p has minimum zero. An anchor need only exist at one legal translation."""
    active=rows(p)
    width=max(h for _,_,h in active)
    require(1<=width<=255 and min(l for _,l,_ in active)==0,"normalized profile")
    if width<=6:
        payload=sum((28 if pair==EMPTY else triangle(*pair))<<(5*i)
                    for i,pair in enumerate(p[0]))
        return 1 | (payload<<1) | (int(p[1])<<36)
    for q in (2,5):
        # These observables strictly separate stock at a fixed capacity once the
        # row is wider than a whole tray (or a single value for mass).
        if any(h-l >= (k if q==2 else 1) for k,l,h in active):continue
        for shift in range(256-width):
            k,l,_=active[0]
            v=WORDS[7*(shift+l)+k-1][q]
            if not all(WORDS[7*(shift+n)+k-1][q]==v for k,l,h in active for n in (l,h)):continue
            if q==5:
                occupied=sum(1<<(k-1) for k,l,h in active)
                return 4 | (v<<3) | (occupied<<19)
            payload=v
            cursor=8
            for k,field in enumerate(FIELDS,1):
                a,b=p[0][k-1]
                if (a,b)!=EMPTY:
                    lo,hi=v*k-b-shift,v*k-a-shift
                    require(0<=lo<=hi<k,"tray anchor")
                    payload|=(triangle(lo,hi)+1)<<cursor
                cursor+=field
            return 2 | (payload<<3)
    payload=width
    for i,(a,b) in enumerate(p[0]):
        payload|=(7 if (a,b)==EMPTY else a%(i+1))<<(8+i*3)
    return (payload<<3) | (int(p[1])<<32)


def pack(body,base,n,k):
    require(0<=base<=n<=255 and 1<=k<=7 and 0<=body<1<<37,"private fields")
    return (body<<19)|(k<<16)|(n<<8)|base


def encode(p,n,k):
    norm,b,_=normalized(p)
    return pack(encode_body(norm),b,n,k)


def decode_body(body):
    """Return mode, width, normalized endpoint or residue rows, uniform flag."""
    mode=3 if body&1 else ((body>>1)&3)
    require(mode<=2 or body&1,"unknown tag")
    payload=body>>3
    items=[]
    if mode==0:
        for i in range(7):
            r=(payload>>(8+3*i))&7
            if r!=7:
                require(r<=i,"impossible residue")
                items.append((i+1,r,r))
        return mode,payload&255,items,bool(body>>32&1)
    if mode==3:
        for i in range(7):
            v=(body>>(1+5*i))&31
            require(v<=28,"invalid endpoint")
            if v<28:items.append((i+1,*unpack_pair(v)))
        uniform=bool(body>>36)
    elif mode==1:
        t=payload&255
        shift=8
        for k,f in enumerate(FIELDS,1):
            v=(payload>>shift)&((1<<f)-1)
            if v:
                a,b=unpack_pair(v-1)
                require(b<k,"invalid tray record")
                items.append((k,t*k-b,t*k-a))
            shift+=f
        uniform=all(a==b for _,a,b in items)
    else:
        grams=payload&65535
        for k in range(1,8):
            if (payload>>(k+15))&1:
                t=(grams+150*k+39)//(150*k+40)
                n,rem=divmod(grams-40*t,150)
                require(rem==0 and 0<=n<=255,"invalid mass")
                items.append((k,n,n))
        uniform=True
    first=min(a for _,a,b in items)
    return mode,max(b for _,a,b in items)-first,[(k,a-first,b-first) for k,a,b in items],uniform


def responses(decoded,base):
    mode,width,active,uniform=decoded
    require(active and 0<=base<=255-width,"range")
    if mode==0:
        # No possible tray or mass agreement. Width >=7 rules out dispatch.
        spare={(-(base+l))%k for k,l,_ in active}
        return (active[0][0] if len(active)==1 else HOLD,HOLD,HOLD,
                next(iter(spare)) if uniform and len(spare)==1 else HOLD,HOLD,HOLD,HOLD)
    data=[WORDS[7*(base+n)+k-1] for k,l,h in active for n in (l,h)]
    return tuple(v if (q!=3 or uniform) and all(row[q]==v for row in data)
                 else HOLD for q,v in enumerate(data[0]))


def operate(word,job):
    require(0<word<1<<56 and ((word>>16)&7)>0,"unprovisioned")
    body,base=word>>19,word&255
    decoded=decode_body(body)
    if job in MOVES:
        step=MOVES[job]
        if 0<=base+step<=255-decoded[1]:return 1,word+257*step
        return HOLD,word
    require(0<=job<7,"job")
    return responses(decoded,base)[job],word
