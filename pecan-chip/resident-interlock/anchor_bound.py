"""Exhaust the fixed seven-cell placement problem independently of the RTL generator."""
from anchor_root import ROOT,need,save,sys
A,B=15,113
def neighbors(word,mask):
    return {word}|{word^(1<<k) for k in range(mask.bit_length()) if mask>>k&1}
def observations(word,mask,drops):
    # Exact controller read at the release edge. The real permanent row
    # differs in at most one observed position. For lower bounds we use
    # only a missing programmed position. For sufficient conditions also
    # permit an unwanted prior position. Afterward the observer can have
    # a different one-bit error in the permanent row.
    u=word&mask
    actual=neighbors(u,u if drops else mask)
    return set().union(*(neighbors(x,mask) for x in actual))
def rows():
    out=[]
    for m in range(128):
        virgin=neighbors(0,m)
        tests=[]
        for only_lost in (True,False):
            one,two=[observations(w,m,only_lost) for w in (A,B)]
            prevent=0 not in one|two
            distinguish=not one&two
            recover=distinguish and not virgin&(one|two)
            tests.append((prevent,distinguish,recover))
        need(tests[0]==tests[1],m)
        prevent,distinguish,recover=tests[0]
        need(prevent==all((w&m).bit_count()>=3 for w in (A,B)),m)
        path_a=[x&~m for x in (2,4,8,1)]
        path_b=[x&~m for x in (16,32,64,1)]
        out.append(dict(local=m,n=m.bit_count(),prevent=prevent,known_start=distinguish,
            with_blank=recover,same_connector=path_a==path_b))
    return out
def count():
    records=rows()
    counts=[]
    for n in range(8):
        subset=[x for x in records if x["n"]==n]
        counts.append([n,len(subset)]+[sum(q[k] for q in subset) for k in ("prevent","known_start","with_blank","same_connector")])
    need(sum(x["prevent"] for x in records)==17 and counts[5][2]==9 and counts[6][2]==7,"five")
    need(sum(x["with_blank"] for x in records)==1 and counts[7][4]==1,"full")
    # Same later protected reading from A, B and an empty slot. The
    # missing positions are the first commands in each measured path.
    collisions=[]
    for w,missing,later in [(A,2,4),(B,16,32),(0,0,1)]:
        real=(w^missing)&55;seen=real^later
        need(seen==1 and (later&55)==later and later.bit_count()==1,"triple")
        collisions.append([w,missing,real,later,seen])
    return dict(columns=["local bits","placements","blocks reopening","name given release",
      "name and exclude blank","identical clean connector strobes"],counts=counts,rows=records,triple=collisions)
if __name__=="__main__":
    import json
    result=count()
    for r in result["counts"]:print(*r)
    if sys.argv[1:]==["--save"]:save(ROOT/"bound.json",result)
    need(result==json.loads((ROOT/"bound.json").read_bytes()),"record")
    print("PASS, protected evidence only",result["triple"])
