"""Offline owner importer for a complete synthetic delivery log. Never an authority."""
import argparse
import json
from pathlib import Path
from profiles import (HOLD, WORDS, INITIAL, NAMES, deliver, compile_profile, positions,
                      migrate, native, require, answer)

FIXED=tuple(4*u for u in range(1792))


def branches(group,job):
    # Rebuild the two prior policies in a common index space. Undelivered
    # answers can put different possible devices into different states.
    cells={}
    for w in group:
        cells.setdefault(WORDS[w//4+7*(w%4)][job],[]).append(w)
    def safe(xs):
        return len({w//28 for w in xs})>1 and len({w//28+w%4 for w in xs})>1
    exact,refusal={},[]
    for x,g in cells.items():
        if safe(g):exact[x]=tuple(g)
        else:refusal.extend(g)
    if refusal:
        if not safe(refusal):refusal.extend(exact.pop(min(exact)))
        exact[HOLD]=tuple(sorted(refusal))
    return exact


def reconstruct(family,events):
    require(family in ("fixed","delivery"),"unknown prior")
    groups={FIXED if family=="fixed" else INITIAL}
    moved=False
    for event in events:
        require(type(event)==list and len(event)==2,"two fields per observation")
        op,outcome=event
        if op=="arrival":
            require(family=="delivery" and not moved and
                    (outcome=="hidden" or (type(outcome)==int and 1<=outcome<=3)),"unexpected delivery")
            groups={deliver(g,None if outcome=="hidden" else outcome) for g in groups}
            moved=True
            continue
        require(op in NAMES,"unknown job")
        require(outcome in ("held","missed","uncertain","cancelled") or
                (type(outcome)==int and 0<=outcome<65535),"invalid reply")
        if outcome=="cancelled":continue
        following=set(groups) if outcome=="uncertain" else set()
        for g in groups:
            children=branches(g,NAMES.index(op))
            if outcome in ("missed","uncertain"):
                following.update(children.values())
            else:
                code=HOLD if outcome=="held" else outcome
                if code in children:following.add(children[code])
        require(following,"no consistent earlier device")
        groups=following
    return groups,moved


def prepare(log):
    # The software model assumes a quiescent source and trustworthy, complete
    # observations. A caller-provided log cannot establish either of those.
    require(set(log)=={"family","complete","events","start","capacity","added"} and
            log["complete"] is True and isinstance(log["events"],list),"incomplete record")
    groups,moved=reconstruct(log["family"],log["events"])
    x,k,d=log["start"],log["capacity"],log["added"]
    require(all(type(n)==int for n in (x,k,d)) and 1<=k<=7 and
            0<=x<=(255 if log["family"]=="fixed" else 252),"owner inventory")
    require((moved and 1<=d<=3) or (not moved and d==0),"owner delivery")
    union=tuple(sorted({w for group in groups for w in group}))
    actual=28*x+4*(k-1)+d
    encoded=migrate(union,actual)
    plan=compile_profile(positions(union))
    report=dict(possible_device_states=len(groups),histories=len(union),stock=x+d,
                protected_record=f"{encoded:032x}",current_answers=dict(zip(
                  NAMES,["held" if value==HOLD else value for value in (answer(plan,q) for q in range(7))])))
    if native(plan):
        low=plan[0][k-1][0]
        report["prior_12_bit_record"]=(k<<9)|((x+d-low)<<8)|low
    return report


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("owner_log",type=Path)
    opts=cli.parse_args()
    print(json.dumps(prepare(json.loads(opts.owner_log.read_bytes())),indent=2))
