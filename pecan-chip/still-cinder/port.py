"""One measured load and one signed blink question per learning record.

This is a new synthetic enrollment of each approved training path. The
separate verifier pins below name these launches, not an old device key.
The gate never accepts a caller-supplied ancestry name on its own.
"""
import argparse
import secrets
from lineage import (CAN, HERE, ORDER, Cinder, Ed25519PrivateKey, digest, load, name,
                     need, validate, floor, verify_path)
from identity import (Load, checked, stamp, gate_ticket,
                      ACTION, RUNNER, RULE, witness)


def boot_tag(tip,challenge):
    # A protected launcher must source tip from the actual signed checkpoint
    # handle it opened, never a string supplied by the requesting host.
    return digest(CAN(dict(kind="pecan.launch/1",checkpoint=tip,challenge=challenge)))


def generate():
    pin,steps=load()
    records=validate(pin,steps)
    device,gate=Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate()
    anchors=dict(device=name(device),gate=name(gate),sessions={})
    examples={}
    for path in ORDER:
        model=Cinder()
        for cue in path:
            model.learn(cue)
        need(digest(model.raw)==records[path]["after"],"replayed weights")
        tip=steps[path]["stamp_id"]
        challenge=secrets.token_hex(32)
        instance=Load(device,boot_tag(tip,challenge),model.raw)
        m=instance.measurement
        t=stamp(gate,gate_ticket(m["stamp_id"]))
        q=instance.infer((1,0),t,anchors["gate"])
        need(q is not None and instance.infer((0,0),t,anchors["gate"]) is None,"response")
        anchors["sessions"][tip]=dict(challenge=challenge,measurement=m["stamp_id"],
                                        ticket=t["stamp_id"])
        examples[path]=[m,t,q]
    return anchors,examples


def read_sessions():
    return tuple(floor.strict_json_loads((HERE/"evidence"/file).read_bytes())
                 for file in ("ports.json","requests.json"))


def attested(pin,steps,anchors,path,packet):
    # The signed packet is checked separately from currency and permission.
    chain=[steps[path[:i]] for i in range(len(path)+1)]
    r=verify_path(pin,chain)
    tip=chain[-1]["stamp_id"]
    trusted=anchors["sessions"][tip]
    m,t,q=packet
    mb,tb,qb=map(checked,packet)
    need(m["issuer"]["issuer_id"]==anchors["device"],"device anchor")
    need(t["issuer"]["issuer_id"]==anchors["gate"],"gate anchor")
    need(m["stamp_id"]==trusted["measurement"] and t["stamp_id"]==trusted["ticket"],
         "different enrolled session")
    expected=dict(kind="pecan.measure/1",device="D9",boot=boot_tag(tip,trusted["challenge"]),
                  weights=r["after"],runner=RUNNER,policy=RULE,path="protected",
                  session=q["issuer"]["issuer_id"])
    need(CAN(mb)==CAN(expected),"load mismatch")
    need(CAN(tb)==CAN(dict(kind="pecan.ticket/1",measurement=m["stamp_id"],
                            challenge=tb["challenge"],action=ACTION)),"ticket mismatch")
    need(CAN(qb)==CAN(dict(kind="pecan.ask/1",measurement=m["stamp_id"],
                           ticket=t["stamp_id"],action=ACTION,decision="request")),"request mismatch")
    return tip


def present(journal,anchors,path,packet):
    attested(journal.pin,journal.steps,anchors,path,packet)
    # This is the single compare-and-spend, after all the evidence checks.
    # Every head has one fixture ticket. The human panel separately armed it.
    if not journal.claim(path):
        return False
    s,n=witness.path("grant ask idle idle main idle idle idle")
    need(n==1 and witness.trace(s)=="seen","lamp protocol")
    return True


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--issue",action="store_true",help="once per new evidence folder")
    args=parser.parse_args()
    if args.issue:
        addr=HERE/"evidence"
        names=[addr/f for f in ("ports.json","requests.json")]
        need(not any(f.exists() for f in names),"keep existing fixtures")
        for f,data in zip(names,generate()):
            with f.open("xb") as out: out.write(CAN(data)+b"\n")
    p,s=load()
    validate(p,s)
    a,examples=read_sessions()
    for path in ORDER:
        attested(p,s,a,path,examples[path])
    print("PASS",len(ORDER),"enrolled loads, tickets and requests.")
