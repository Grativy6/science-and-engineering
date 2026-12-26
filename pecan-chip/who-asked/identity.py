"""One toy attester, one question, one request and one independent gate report.

The trusted boundaries are hypotheses. This file runs in one Python process.
There is no network, real device identity, clock, persistent key or lamp.
"""
import base64
import hashlib
import json
from pathlib import Path
import secrets
import sys
import os

BASE = Path(__file__).resolve().parent
sys.path[:0] = [str(BASE),str(BASE.parent/"the-witness")]
import emitter
import witness

# Use the actual read-only implementation from Book of PEACHES.
if os.getenv("PEACHES_BOOK_ROOT"):
    sys.path.insert(0,os.environ["PEACHES_BOOK_ROOT"])
from peaches_book import floor
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

VALID = "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"
MEDIA = "application/json"
CAN = floor.canonical_bytes
def source(name):
    # The application profile measures LF-normalized files across OS checkouts.
    return (BASE/name).read_bytes().replace(b"\r\n",b"\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()


RUBRIC = floor.derive_rubric_id("text/markdown",source("rubric.md"))
POLICY = source("amber.json")
ACTION = json.loads(POLICY)
# Independently frozen reference measurements in this demonstration.
RUNNER = "8ccdd4dd8f1bec106b0e7c7450daaf54d516c09a86bd11ab6d10cd1e382b0a8c"
RULE = "4edb50db6510446f9923435d7b3db748e9fc5877f6e023664191a5ca2d19b4ff"
MODELS = {
    "6f0c7080cb19994e417cf4e8c7a67f9df36997d0ea8826ee7993d040a5f7f724": "Cinder",
    "134f7d2c059926a80d0b771911fcd10d8c751ec0a8e392f8c81ee127d9479b52": "Juniper"
}
CLAIMED = "2026-12-26T00:00:00Z"  # same synthetic time for every stamp


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def name(key):
    return floor.derive_issuer_id(key.public_key().public_bytes_raw())


def stamp(key,body):
    unsigned=floor.prepare_unsigned_stamp(public_key=key.public_key().public_bytes_raw(),
        declaration=CAN(body),media_type=MEDIA,claimed_at=CLAIMED,
        nonce=secrets.token_bytes(32),rubric_id=RUBRIC)
    return floor.prepare_floor_stamp(unsigned,key.sign(floor.issuer_signature_message(unsigned)))


def checked(st):
    report=floor.verify_floor_stamp(st)
    need(report["status"]==VALID,"floor")
    need(st["rubric_id"]==RUBRIC and st["declaration"]["media_type"]==MEDIA,"rubric")
    encoded=st["declaration"]["bytes"]
    raw=base64.urlsafe_b64decode(encoded+"="*(-len(encoded)%4))
    body=floor.strict_json_loads(raw)
    need(type(body) is dict and raw==CAN(body),"noncanonical declaration")
    return body


def form(x,fields):
    return set(x)==set(fields.split()) and all(type(v) is str for v in x.values())


def device_claim(boot,load_id,weights,mode="protected"):
    return dict(kind="pecan.measure/1",device="D9",boot=boot,
                weights=digest(weights),runner=digest(source("emitter.py")),
                policy=digest(POLICY),path=mode,session=load_id)


def gate_ticket(mid):
    return dict(kind="pecan.ticket/1",measurement=mid,challenge=secrets.token_hex(32),
                action=ACTION)


class Load:
    """A disposable instance. This role has no interface for host-provided decisions."""
    def __init__(self,device,boot,weights):
        self._session=Ed25519PrivateKey.generate()
        self._model=bytes(weights)
        self.measurement=stamp(device,device_claim(boot,name(self._session),self._model))

    def infer(self,features,ticket,gate_issuer):
        t=checked(ticket)
        need(ticket["issuer"]["issuer_id"]==gate_issuer and
             CAN(t.get("action"))==CAN(ACTION) and t.get("kind")=="pecan.ticket/1" and
             t.get("measurement")==self.measurement["stamp_id"],"ticket at emitter")
        decision=emitter.emit(self._model,features,POLICY,t["measurement"],ticket["stamp_id"])
        return None if decision is None else stamp(self._session,decision)


def match(stamps,pins):
    """Historical origin only. Check all three proofs, then the application bindings."""
    m,t,q=stamps
    try:
        mb,tb,qb=map(checked,stamps)
    except ValueError as exc:
        return None,str(exc)
    if m["issuer"]["issuer_id"]!=pins["device"]:
        return None,"device"
    if not form(mb,"kind device boot session weights runner policy path") or (
            mb["kind"]!="pecan.measure/1" or mb["device"]!="D9" or not mb["boot"]):
        return None,"measurement"
    if mb["path"]!="protected":
        return None,"relay"
    if mb["weights"] not in MODELS or mb["runner"]!=RUNNER or mb["policy"]!=RULE:
        return None,"image"
    if t["issuer"]["issuer_id"]!=pins["gate"]:
        return None,"gate"
    if (set(tb)!={"kind","measurement","challenge","action"} or
        tb["kind"]!="pecan.ticket/1" or tb["measurement"]!=m["stamp_id"] or
        type(tb["challenge"]) is not str or len(tb["challenge"])!=64 or
        CAN(tb["action"])!=CAN(ACTION)):
        return None,"ticket"
    if q["issuer"]["issuer_id"]!=mb["session"]:
        return None,"signer"
    expected=dict(kind="pecan.ask/1",measurement=m["stamp_id"],ticket=t["stamp_id"],
                  action=ACTION,decision="request")
    if CAN(qb)!=CAN(expected):
        return None,"scope"
    return MODELS[mb["weights"]],"bound"


def session_context(boot,measurement_id,ticket_id,owner="Cinder",panel="active"):
    # A test harness supplies trusted gate inputs before any submitted request.
    # The gate pins its own load and ticket. The host never supplies this state.
    return dict(boot=boot,load=measurement_id,outstanding=ticket_id,owner=owner,
                panel=panel,spent=False,seal=255,light=255)


def inspect_request(bundle,pins,context):
    who,reason=match(bundle,pins)
    if who is not None:
        m,t,_=bundle
        if checked(m)["boot"]!=context["boot"] or m["stamp_id"]!=context["load"]:
            reason="retired-load"
        elif context["spent"] or context["seal"]!=255 or t["stamp_id"]!=context["outstanding"]:
            reason="replay"
        elif context["panel"]!="active":
            reason="panel"
        elif who!=context["owner"]:
            reason="different-model"
        else:
            reason="admit"
    return dict(who=who,reason=reason)


def drive(verdict,context,cut):
    # The controller uses the preceding Witness experiment's independent
    # human panel, fixed route and two persistent record locations.
    admitted=verdict["reason"]=="admit"
    panel={"active":1,"stopped":2,"absent":0}[context["panel"]]
    s=witness.State(panel=panel,seal=context["seal"],proof=context["light"])
    n=0
    if admitted:
        tail={"none":"ask idle idle main idle idle idle",
              "before":"ask idle main",
              "after":"ask idle idle blackout",
              "miss":"ask idle miss main idle idle idle",
              "withdraw":"ask idle stop idle",
              "after-claim":"blackout"}[cut]
        for event in tail.split():
            n+=int(witness.edge(s,event))
            s=witness.transition(s,event)
    context["seal"],context["light"]=s.seal,s.proof
    if s.panel==2: context["panel"]="stopped"
    report="seen" if witness.trace(s)=="seen" else (
        "unknown" if s.seal!=255 else "no start")
    return dict(**verdict,consumed=admitted,seal=s.seal,light=s.proof,
                observation=report),n


def decision_record(bundle,context,result):
    return dict(kind="pecan.gate-report/1",evidence=[x["stamp_id"] for x in bundle],
                context=dict(context),result=result)


def operate(bundle,gate,pins,context,cut="none"):
    # The fixture is serialized. No new request is admitted while one is live.
    prior=dict(context)
    verdict=inspect_request(bundle,pins,prior)
    if verdict["reason"]=="admit":
        # Assumed durable atomic compare-and-spend, before the first lamp step.
        context["spent"]=True
    result,n=drive(verdict,context,cut)
    record=stamp(gate,decision_record(bundle,prior,result))
    return record,n


def verify_record(bundle,record,pins,prior):
    # This replays an archived gate report. It never opens a live authorization.
    body=checked(record)
    need(record["issuer"]["issuer_id"]==pins["gate"],"report issuer")
    need(match(bundle,pins)[1]!="floor","invalid signed input")
    result=body["result"]
    need(CAN(body)==CAN(decision_record(bundle,prior,result)),"report links")
    expected=inspect_request(bundle,pins,prior)
    need(result["who"]==expected["who"] and result["reason"]==expected["reason"],
         "policy replay")
    options=[drive(expected,dict(prior),c)[0] for c in ("none","before","after","after-claim")]
    need(any(CAN(result)==CAN(o) for o in options),"impossible record")
    return result
