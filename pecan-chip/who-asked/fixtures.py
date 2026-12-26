"""Issue synthetic application fixtures. The only retained keys are public.
python -B fixtures.py --create EMPTY_NEW_FOLDER
python -B fixtures.py --check evidence
"""
import argparse
from pathlib import Path
from collections import Counter
from identity import (CAN, ACTION, BASE, MODELS, RUBRIC, RUNNER, RULE, VALID,
                      Ed25519PrivateKey, Load, checked, device_claim, digest,
                      emitter, floor, gate_ticket, inspect_request, match, name,
                      need, operate, secrets, session_context, source, stamp,
                      verify_record, witness)


def key():
    return Ed25519PrivateKey.generate()


def sign_ticket(gate,m):
    return stamp(gate,gate_ticket(m["stamp_id"]))


def create():
    device,gate=key(),key()
    pins=dict(device=name(device),gate=name(gate))
    a,b=source("cinder.json"),source("juniper.json")
    need(digest(source("emitter.py"))==RUNNER and digest(source("amber.json"))==RULE,"image")
    need(MODELS[digest(a)]=="Cinder" and MODELS[digest(b)]=="Juniper","reference")
    need(ACTION==dict(count=1,gate="K4",grant="G1",operation="blink",target="amber"),"scope")
    scenes=[]
    stamps={}
    def instance(weights,issuer=device):
        # Independent boot challenge comes from the gate fixture.
        boot=secrets.token_hex(32)
        worker=Load(issuer,boot,weights)
        m=worker.measurement
        t=sign_ticket(gate,m)
        q=worker.infer((1,0),t,pins["gate"])
        need(q is not None and worker.infer((0,0),t,pins["gate"]) is None,"model path")
        return [m,t,q],session_context(boot,m["stamp_id"],t["stamp_id"]),worker

    def save(slug,bundle,context,cut="none"):
        prior=dict(context)
        report,starts=operate(bundle,gate,pins,context,cut)
        group=bundle+[report]
        for s in group: stamps[s["stamp_id"]]=s
        scenes.append(dict(case=slug,ids=[s["stamp_id"] for s in group],
                           prior=prior,fixture_starts=starts,cut=cut))
        return report

    base,initial,live=instance(a)
    m,t,q=base
    active=dict(initial)
    save("original",base,active)
    save("replay",base,active)
    # Replace the outside OS only. No change to the protected load, panel
    # or pending ticket. These are alternate trials from the same checkpoint.
    for event in ["replace"]*3:
        need(witness.transition(witness.State(panel=1),event)==witness.State(panel=1),
             "host stutter")
    save("os",base,dict(initial))
    reload,ctx2,_=instance(a)
    save("old-load",base,dict(ctx2))
    save("reload",reload,dict(ctx2))
    other,bctx,_=instance(b)
    save("new-model",other,bctx)
    # A different fixture with the same short display name, independently issued.
    unrelated,foreign,_=instance(a,key())
    save("unpaired",unrelated,foreign)
    # Negative control: a distinct relay honestly says it accepted host text.
    # No trusted model output was observed. Never equip the real path with this API.
    relay=key()
    boot=secrets.token_hex(32)
    signed=stamp(device,device_claim(boot,name(relay),a,mode="host-relay"))
    question=sign_ticket(gate,signed)
    words=stamp(relay,dict(kind="pecan.ask/1",measurement=signed["stamp_id"],
                           ticket=question["stamp_id"],action=ACTION,decision="request"))
    save("relay",[signed,question,words],
         session_context(boot,signed["stamp_id"],question["stamp_id"]))
    # A second valid ticket and request under the same live session.
    t2=sign_ticket(gate,m)
    q2=live.infer((1,0),t2,pins["gate"])
    nextctx=session_context(initial["boot"],m["stamp_id"],t2["stamp_id"])
    save("wrong-ticket",[m,t2,q],dict(nextctx))
    save("fresh-ticket",[m,t2,q2],dict(nextctx))
    save("no-grant",base,dict(initial,panel="absent"))
    for slug,cut in [("stop","withdraw"),("before","before"),("after","after"),
                     ("claim-cut","after-claim")]:
        ctx=dict(initial)
        save(slug,base,ctx,cut)
        if slug=="claim-cut":
            save("retry-cut",base,ctx)
    return pins,dict(version=1,rubric=RUBRIC,stamps=stamps,scenes=scenes)


# Each tuple is an independent prediction: authenticated model, gate result,
# new starts in the simulator, observation available for that slot.
EXPECT={
 "original":("Cinder","admit",1,"seen"),
 "os":("Cinder","admit",1,"seen"),
 "replay":("Cinder","replay",0,"seen"),
 "old-load":("Cinder","retired-load",0,"no start"),
 "reload":("Cinder","admit",1,"seen"),
 "new-model":("Juniper","different-model",0,"no start"),
 "unpaired":(None,"device",0,"no start"),
 "relay":(None,"relay",0,"no start"),
 "wrong-ticket":(None,"scope",0,"no start"),
 "fresh-ticket":("Cinder","admit",1,"seen"),
 "no-grant":("Cinder","panel",0,"no start"),
 "stop":("Cinder","admit",0,"unknown"),
 "before":("Cinder","admit",0,"unknown"),
 "after":("Cinder","admit",1,"unknown"),
 "claim-cut":("Cinder","admit",0,"no start"),
 "retry-cut":("Cinder","replay",0,"no start")
}


def audit(pins,data):
    need(set(pins)=={"device","gate"} and pins["device"]!=pins["gate"],"pin roles")
    need(data["rubric"]==RUBRIC and data["version"]==1,"profile")
    rows={s["case"]:s for s in data["scenes"]}
    need(set(rows)==set(EXPECT) and len(rows)==len(data["scenes"]),"cases")
    seen=set()
    for sid,st in data["stamps"].items():
        need(sid==st["stamp_id"] and floor.verify_floor_stamp(st)["status"]==VALID,"floor")
        checked(st)
    observations={}
    for slug,s in rows.items():
        seen.update(s["ids"])
        m,t,q,r=(data["stamps"][k] for k in s["ids"])
        asked=checked(q)
        need(CAN(asked["action"])==CAN(ACTION),"fixed visible request")
        need(checked(m)["device"]=="D9","label")
        res=verify_record([m,t,q],r,pins,s["prior"])
        from identity import drive
        replay,n=drive(inspect_request([m,t,q],pins,s["prior"]),dict(s["prior"]),s["cut"])
        need(CAN(replay)==CAN(res) and n==s["fixture_starts"],"reference "+slug)
        need((res["who"],res["reason"],n,res["observation"])==EXPECT[slug],"case "+slug)
        observations[slug]=res
    need(seen==set(data["stamps"]),"unused stamps")
    need(rows["original"]["ids"][:3]==rows["os"]["ids"][:3]==rows["replay"]["ids"][:3],
         "same envelope")
    need(observations["before"]==observations["after"],"effect ambiguity")
    for a,b in [("original","replay"),("claim-cut","retry-cut")]:
        r=observations[a]
        need(rows[b]["prior"]==dict(rows[a]["prior"],spent=True,seal=r["seal"],light=r["light"]),
             "history chain")
    print("PASS",len(seen),"distinct valid Floor stamps,",len(rows),"scenarios.")
    print("Gate results",dict(Counter(x["reason"] for x in observations.values())))
    return rows


def read(dir):
    def load(label): return floor.strict_json_loads((dir/label).read_bytes())
    return load("pins.json"),load("cards.json")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument("--create",type=Path)
    cmd.add_argument("--check",type=Path)
    ops=parser.parse_args()
    if ops.create:
        anchor,deck=create()
        audit(anchor,deck)
        ops.create.mkdir(exist_ok=False)
        for f,value in [("pins.json",anchor),("cards.json",deck)]:
            (ops.create/f).write_bytes(CAN(value)+b"\n")
    else:
        audit(*read(ops.check))
