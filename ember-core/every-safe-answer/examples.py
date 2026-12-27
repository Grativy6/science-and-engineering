"""Prepare a small offline demonstration from the two codecs and old reader."""
from pathlib import Path
import json
import sys
from catalog import Catalog,collect
from compact import (HERE,compile_profile,positions,encode,decode_body,normalized,translate,
                     record,MODES,WORDS,require,answer,operate,MOVES)
sys.path.insert(0,str(HERE.parent/"the-same-listener"))
from replay import reconstruct

def fmt(x,n):
    return f"{x:0{n}X}"


def samples():
    templates,_=collect()
    catalog=Catalog(templates)
    results=[]
    def add(name,note,p,n,k,job):
        norm,base,w=normalized(p)
        direct=encode(p,n,k)
        card=dict(name=name,note=note,old=fmt(record(p,n,k),32),direct=fmt(direct,14),
                  kind=MODES[decode_body(direct>>19)[0]],width=w,base=base,n=n,k=k,job=job)
        if norm in templates and (n-base,k) in templates[norm]:
            key=catalog.encode(p,n,k)
            restored,stock,cap=catalog.restore(key)
            require((stock,cap)==(n,k),"owner")
            card.update(code=key,first=key-base,shape=fmt(record(normalized(restored)[0],0,0),32))
        for q in range(7):
            expected=answer(p,q)
            require(operate(direct,q)[0]==expected,"direct example")
            if "code" in card:require(answer(restored,q)==expected,"indexed example")
        results.append(card)
    def saved(name,note,events,n,k,job,family="fixed"):
        g,_=reconstruct(family,events)
        s=positions({w for item in g for w in item})
        require((n,k) in s,"impossible example")
        add(name,note,compile_profile(s),n,k,job)

    saved("Three trays","The listener heard three trays with one place to spare. Add one peach, then another. Watch the full packing answer disappear while the tray count still agrees.",
          [["Packing",769]],17,6,1)
    saved("Two neighbors","At two places per tray, nine trays leave 17 or 18 peaches. A delivery of one pushes only the upper count into a tenth tray.",
          [["Capacity",2],["Trays",9]],17,2,2)
    saved("Two dates","A delivery of one to three peaches followed a one-tray report. A new answer must preserve yesterday’s possibilities too.",
          [["Packing",259],["arrival","hidden"],["Dispatch",258]],6,7,0,"delivery")
    saved("Spare places","At capacity three, zero and 255 leave no spare places. The interior can disagree. This full range also prevents any stock change.",
          [["Capacity",3]],17,3,3)
    for norm,slots in templates.items():
        if decode_body(catalog.body[norm])[0]==2:
            key=catalog.curves[catalog.class_for[norm]]
            base=next(i for i in range(len(key)//14) if key[14*i+10:14*i+12]!=b"\xff\xff")
            n,k=min(slots)
            add("Same mass","Different counts can weigh the same once the trays are included. Shift the stock one step to test that agreement.",
                translate(norm,base),n+base,k,5)
            break
    # A collision on today's seven outputs, width, capacity and owner stock.
    seen={}
    for norm,slots in templates.items():
        curve=catalog.curves[catalog.class_for[norm]]
        if len(curve)<42:continue
        for n,k in sorted(slots):
            index=(len(curve),curve[:14],n,k)
            if index not in seen:seen[index]=norm
            other=seen[index]
            difference=[q for q in range(7) if answer(translate(norm,1),q)!=answer(translate(other,1),q)]
            if difference:
                text="Both twins have the same owner stock, capacity, limits and seven replies. Add one to each. Their answers diverge, so the record must distinguish them."
                add("Twin A",text,other,n,k,difference[0])
                add("Twin B",text,norm,n,k,difference[0])
                break
        if results[-1]["name"]=="Twin B":break
    # Search a missed-delivery union that is not one of the catalog templates.
    for job in ("Capacity","Packing","Trays","Spare","Crates","Mass","Dispatch"):
        if results[-1]["name"]=="Missed reply":break
        for nxt in ("Trays","Dispatch","Packing","Mass","Spare","Capacity","Crates"):
            try:groups,_=reconstruct("fixed",[[job,"missed"],[nxt,"held"]])
            except ValueError:continue
            union=positions({w for s in groups for w in s})
            if len(groups)<2:continue
            p=compile_profile(union)
            if normalized(p)[0] in templates:continue
            n,k=min(union)
            add("Missed reply",f"A {job.lower()} answer was saved but never heard. The listener then heard a refusal on {nxt.lower()}. This union is outside the catalog. The direct record still works.",p,n,k,2)
            break
    require(len(results)==8,"demonstration coverage")
    return results

if __name__=="__main__":
    cases=samples()
    for c in cases:print(c["name"],c["kind"],c["n"],c["k"],c.get("code"),c["job"])
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(cases,f,indent=1,ensure_ascii=False)
