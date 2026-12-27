"""Check whole future reply curves and the exact coding bound."""
import json
import sys
from compact import (require, EMPTY, MOVES, HOLD, WORDS, rows, normalized,
                     pack, decode_body, encode_body, responses, operate,
                     translate, answer, MODES, compile_profile)
from catalog import Catalog, collect, WORDS7


def direct_check(norm,body,stream):
    decoded=decode_body(body)
    span=256-decoded[1]
    require(span*14==len(stream),"width")
    if decoded[0]:
        # The normalized profile must be exactly recovered in these modes.
        require(decoded[2]==rows(norm) and decoded[3]==norm[1],"endpoint decode")
    for base in range(span):
        actual=responses(decoded,base)
        if any((v&65535)!=ref for v,ref in zip(actual,WORDS7.unpack_from(stream,base*14))):
            raise ValueError((norm,body,base,actual))
    return span


def test_other():
    # Include the missed capacity example and profiles created independently
    # of the old family generator. No fitted catalog indices are needed.
    fixtures=[{(n,k) for n in range(256) for k in range(1,8)},
              {(0,3),(1,3),(255,3)}, {(29,1),(33,7)}, {(32,2),(71,7)},
              {(2,5),(10,6),(18,7)}, {(1,1),(252,7),(133,4),(103,4)}]
    for k in range(1,8):
        for width in (1,5,6,7,8,13,127,254,255):
            fixtures.append({(0,k),(width,k),(width//2,1+(k+width)%7)})
    for slots in fixtures:
        p=compile_profile(slots)
        norm,b,w=normalized(p)
        body=encode_body(norm)
        for base in range(256-w):
            active=translate(norm,base)
            expected=tuple(answer(active,q) for q in range(7))
            require(responses(decode_body(body),base)==expected,"independent fixture")
    return len(fixtures)


def check():
    templates,count=collect()
    c=Catalog(templates)
    print("Compiled",c.meta,flush=True)
    positions=slots=changes=0
    examples={}
    for norm,members in templates.items():
        j=c.class_for[norm]
        body=c.body[norm]
        span=direct_check(norm,body,c.curves[j])
        require(span==c.entries[j][0],"positions")
        positions+=span
        mode=MODES[decode_body(body)[0]]
        if mode not in examples:
            n,k=min(members)
            examples[mode]=dict(rows=rows(norm),uniform=norm[1],current=[n,k],
                                direct=pack(body,0,n,k),code=c.encode(norm,n,k))
        for n,k in members:
            slots+=1
            first=c.encode(norm,n,k)
            for base in {0,span-1}:
                prior,x,cap=c.restore(first+base)
                shape,minimum,width=normalized(prior)
                require(c.class_for[shape]==j and minimum==base and x==n+base and cap==k,
                        "catalog changed private stock or behavior")
                require(c.encode(prior,x,cap)==first+base,"roundtrip")
                word=pack(body,base,n+base,k)
                require(0<word<1<<56 and (word>>8)&255==x and (word>>16)&7==k,"owner")
        n,k=min(members)
        for base in sorted({0,span-1,span//2}):
            for job,d in MOVES.items():
                current=pack(body,base,base+n,k)
                status,next_word=operate(current,job)
                if 0<=base+d<span:
                    require(status==1 and next_word==pack(body,base+d,base+d+n,k),"carry")
                else:require(status==HOLD and next_word==current,"boundary")
                changes+=1
    require(positions==c.meta["translated_templates"],"visited translations")
    # Disjoint, gapless catalog index intervals. Each row has span possible
    # positions for every distinct (relative inventory, capacity) combination.
    end=1
    for i,(span,possibilities) in enumerate(c.entries):
        require(end==c.starts[i],"gap")
        end+=span*len(possibilities)
    require(end==c.size+1 and 2**23<c.size<2**24,"24-bit range")
    for bad in [0,c.size+1,(1<<24)-1]:
        try:c.restore(bad)
        except ValueError:continue
        raise ValueError("invalid decoder")
    extra=test_other()
    print("PASS",positions*7,"answers",slots,"normalized inputs",changes,"move probes",extra,"extra profiles",flush=True)
    return dict(source=dict(count),**c.meta,normalized_inputs=slots,answers=positions*7,
                moves=changes,additional_profiles=extra,examples=examples)


if __name__=="__main__":
    result=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
