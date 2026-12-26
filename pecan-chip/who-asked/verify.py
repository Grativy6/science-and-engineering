"""Deterministic integration audit. No keys or live hardware needed."""
from pathlib import Path
import hashlib
import itertools
from collections import Counter
import cryptography
from identity import (BASE, CAN, MODELS, RULE, RUNNER, checked, digest, drive, emitter,
                      floor, inspect_request, match, need, source, verify_record)
from fixtures import audit, read


def checks():
    pins,deck=read(BASE/"evidence")
    rows=audit(pins,deck)
    need(RUNNER==digest(source("emitter.py")) and RULE==digest(source("amber.json")),
         "measured profile")
    for label,truth in [("Cinder",[0,0,1,0]),("Juniper",[0,1,1,1])]:
        model=source(label.lower()+".json")
        need(MODELS[digest(model)]==label,"model measurement")
        actual=[int(emitter.forward(model,x)) for x in itertools.product(range(2),repeat=2)]
        need(actual==truth,"integer inference")
    stamps=deck["stamps"]
    def packet(case):
        return [stamps[s] for s in rows[case]["ids"]]
    groups=[sorted({s["ids"][i] for s in rows.values()}) for i in range(3)]
    need(list(map(len,groups))==[5,6,6],"unique cards")
    # Specify all accepted historical triples before crossing the records.
    bound={tuple(rows[k]["ids"][:3]):v for k,v in
        [("original","Cinder"),("fresh-ticket","Cinder"),("reload","Cinder"),
         ("new-model","Juniper")]}
    results=Counter()
    for ids in itertools.product(*groups):
        bundle=[stamps[id_] for id_ in ids]
        who,reason=match(bundle,pins)
        need(who==bound.get(ids) and (who is not None)==(reason=="bound"),"crossing")
        results[reason]+=1
    print("Full 5 x 6 x 6 crossing",dict(results))
    # Alternate panel decisions for genuine evidence and all 256 seal values.
    total=approved=0
    bundle=packet("original")[:3]
    prior=rows["original"]["prior"]
    for panel,spent,owner,seal in itertools.product(
            ("active","absent","stopped"),(True,False),("Cinder","Juniper"),range(256)):
        state=dict(prior,panel=panel,spent=spent,owner=owner,seal=seal)
        v=inspect_request(bundle,pins,state)
        expected=panel=="active" and not spent and owner=="Cinder" and seal==255
        need((v["reason"]=="admit")==expected and v["who"]=="Cinder","decision")
        performed,n=drive(v,dict(state),"none")
        need(n==int(expected) and performed["consumed"]==expected,"lamp")
        total+=1
        approved+=n
    print("Panel/ledger states",total,"eligible",approved)
    # Link checks only. All three individually valid records pre-exist.
    for axis in ["boot","load","outstanding"]:
        state=dict(prior)
        state[axis]=rows["reload"]["prior"][axis]
        need(inspect_request(bundle,pins,state)["reason"]!="admit",axis)
    for slot in ("device","gate"):
        wrong=dict(pins)
        wrong[slot]=bundle[2]["issuer"]["issuer_id"]
        need(match(bundle,wrong)[0] is None,"independent pin")
    report=packet("original")[3]
    for case in ["reload","new-model","fresh-ticket","no-grant","replay"]:
        try:
            verify_record(packet(case)[:3],report,pins,rows[case]["prior"])
        except ValueError:
            pass
        else:
            raise ArithmeticError("mismatched report accepted: "+case)
    # Compare receipts from before and after an unobserved edge. The
    # external test count is deliberately absent from the signed assertion.
    need(checked(packet("before")[3])==checked(packet("after")[3]),"ambiguity")
    need(checked(report)==checked(packet("os")[3]),"host-only change")
    print("PASS 8 inference inputs, 3 context changes, 2 pin changes, 5 report substitutions.")
    size=[len(CAN(s)) for s in packet("original")]
    print("Canonical bytes for one synthetic exchange",size,"total",sum(size))
    print("Floor checker source SHA256",hashlib.sha256(
          Path(floor.__file__).read_bytes()).hexdigest())
    print("cryptography",cryptography.__version__)


if __name__=="__main__":
    checks()
