"""Compare the compiler against all compatible prior worlds, including holds."""
from collections import Counter
import hashlib
import json
import struct
import sys
from profiles import (HERE, Policy, HOLD, WORDS, MOVES, histories, require, compile_profile,
                      record, native, answer, translate, migrate, positions)
sys.path.insert(0,str(HERE.parent/"the-second-answer"))
from closure import oracle

def supports_separate_pair(slots):
    # This is a diagnostic, never a condition for entry. Test whether EACH
    # current record has some other record with a different current count
    # such that their combined past support has at least two values.
    return all(any(n!=m and len(xs|ys)>=2 for (m,c),ys in slots.items())
               for (n,k),xs in slots.items())


def witness():
    p=Policy()
    actual=18*7+2
    cap,a=p.step(1,0,actual)
    trays,b=p.step(a,2,actual)
    require((cap,trays)==(3,6),"six trays")
    possibilities=p.states[b]
    bad=[w//7 for w in possibilities if WORDS[w][2]!=WORDS[(w//7^1)*7+2][2]]
    require(bad==[18] and [w//7 for w in possibilities]==[16,17,18],"reset witness")
    only_capacity=compile_profile(positions([4*w for w in p.states[a]]))
    require(WORDS[2][3]==WORDS[255*7+2][3]==0 and answer(only_capacity,3)==HOLD,"interior residue")
    # A missed capacity statement was debited. A full plan was then held.
    # The listener can be in any branch whose private reader gave that hold.
    hidden={}
    for w in p.states[1]:
        _,i=p.step(1,0,w)
        shown,j=p.step(i,1,w)
        if shown==HOLD:hidden[j]=p.states[j]
    require(len(hidden)==7,"missed capacity")
    union=tuple(sorted({4*w for s in hidden.values() for w in s}))
    answered=answer(compile_profile(positions(union)),0)
    require(len(union)==1792 and answered==HOLD,"union leak")
    require({answer(compile_profile(positions([4*w for w in h])),0) for h in hidden.values()}==set(range(1,8)),
            "single branch control")
    for missing,world in [((),0),((0,4),8),((0,),0)]:
        try:migrate(missing,world)
        except ValueError:continue
        raise ValueError("invalid source accepted")
    return dict(initial=b,prospects=[16,17,18],reset_hold=bad,possible_devices=len(hidden),
                missed_union=len(union),spare_counterexample=a)


def check():
    rows=[Counter(),Counter()]
    recipe=oracle()
    require(tuple(recipe)==WORDS,"recipe agreement")
    digest=hashlib.sha256()
    corner=None
    for family,i,s in histories():
        stats=rows[family]
        stats["sets"]+=1
        stats["members"]+=len(s)
        views=positions(s)
        require(len({n for n,k in views})>=2 and len({x for group in views.values() for x in group})>=2,
                "unsafe source")
        profile=compile_profile(views)
        stats["one_native_pair"]+=int(native(profile))
        stats["one_capacity"]+=int(len({k for n,k in views})==1)
        if not supports_separate_pair(views):
            stats["no_individual_partner_cover"]+=1
            if corner is None or len(s)<len(corner["worlds"]):
                corner=dict(family=family,id=i,worlds=[(w//28,w//28+w%4,1+w//4%7) for w in s])
        # Re-observe every private inventory from the actual serialized word.
        # All profile bits are constant within a given observer state.
        bits=record(profile,0,0)
        digest.update(struct.pack("<BI",family,i)+bits.to_bytes(16,"little"))
        for w in s:
            u=(w//4)+7*(w%4)
            n,k=divmod(u,7)
            require(w//28 in views[n,k+1] and (bits>>113)&2047==0,"slot")
            lo=(bits>>(16*k))&255
            hi=(bits>>(16*k+8))&255
            require(lo<=n<=hi and bits>>124==9,"membership")
        # Compare with the full truth table on every job including the
        # spare-place operation which does not follow endpoint monotonicity.
        actual={n*7+k-1 for n,k in views}
        for q in range(7):
            values={recipe[w][q] for w in actual}
            expected=next(iter(values)) if len(values)==1 else HOLD
            require(answer(profile,q)==expected,"truth table mismatch")
            stats["clear" if expected>=0 else "held"]+=1
            if q==3 and not profile[1]:
                endpoints={recipe[7*n+k][3] for k,pair in enumerate(profile[0])
                    if pair!=(255,0) for n in pair}
                stats["wrong_endpoint_spares"]+=int(len(endpoints)==1)
        smallest=min(n for n,k in views)
        largest=max(n for n,k in views)
        for d in MOVES.values():
            allowed=0<=smallest+d and largest+d<=255
            shifted=translate(profile,d)
            require((shifted is not None)==allowed,"boundary")
            if allowed:
                rebuilt=compile_profile({(n+d,k) for n,k in views})
                require(rebuilt==shifted,"translation failed")
            stats["accepted_move" if allowed else "held_move"]+=1
    require([a["sets"] for a in rows]==[4117,110893],"coverage")
    require([a["members"] for a in rows]==[49451,2446926],"inventories")
    for a in rows:
        require(a["clear"]+a["held"]==a["sets"]*7 and
                a["accepted_move"]+a["held_move"]==a["sets"]*6,"row coverage")
    result=dict(fixed=rows[0],delivery=rows[1],example=corner,negative=witness(),profile_digest=digest.hexdigest())
    print("PASS full prior coverage",json.dumps(result),flush=True)
    return result

if __name__=="__main__":
    out=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(out,f,indent=1)
