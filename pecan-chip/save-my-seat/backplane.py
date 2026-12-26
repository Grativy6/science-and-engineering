"""Signed enrollment, disposable example messages and a passive backplane.
The earlier exercise is a source of toy models only. No key is inherited.
"""
import base64,itertools,secrets,sys
from pathlib import Path
from reader import Reader,RequestEdge,Tag,active,PAIR,REMOVE,RENEW,RETIRE,ASK,OWNERS,LAMPS,agent

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"under-one-roof"))
from ports import actors,need,name,digest,encode,emitter,floor,CAN,Ed25519PrivateKey,CLAIMED,MEDIA,VALID

RULE=floor.derive_rubric_id("text/markdown",(HERE/"rubric.md").read_bytes().replace(b"\r\n",b"\n"))


def issue(key,message):
    unsigned=floor.prepare_unsigned_stamp(public_key=key.public_key().public_bytes_raw(),
        declaration=CAN(message),media_type=MEDIA,nonce=secrets.token_bytes(32),
        claimed_at=CLAIMED,rubric_id=RULE)
    return floor.prepare_floor_stamp(unsigned,key.sign(floor.issuer_signature_message(unsigned)))


def read(stamp,pin):
    need(floor.verify_floor_stamp(stamp)["status"]==VALID,"invalid stamp")
    need(stamp["issuer"]["issuer_id"]==pin and stamp["rubric_id"]==RULE and
         stamp["declaration"]["media_type"]==MEDIA,"issuer or rubric")
    b=stamp["declaration"]["bytes"]
    raw=base64.urlsafe_b64decode(b+"="*(-len(b)%4))
    obj=floor.strict_json_loads(raw)
    need(type(obj) is dict and CAN(obj)==raw,"typed declaration")
    return obj


def models():
    original=actors()
    # Each seat has a primary module, a replacement running the same model,
    # and a different toy with its own key and no continuity entitlement.
    return [[original[i][0],original[i][0],encode(dict(
        hidden=[[3+i,1,0],[0,2,0]],readout=[1,0,-2]))] for i in range(4)]


def route(seat):
    return "H1/seat-"+str(seat+1)


def descriptor(t,roster):
    module=roster[t.seat][t.slot-1]
    return dict(address=route(t.seat),module=module["issuer"],model=module["model"],
                slot=t.slot,binding=t.epoch,grant=t.grant,lamp=LAMPS[t.lamp],action="blink",count=1)


def ask(tag,challenge,roster):
    return dict(kind="seat.ask/1",challenge=challenge["stamp_id"],**descriptor(tag,roster))


def valid_tag(t):
    return all(type(v) is int for v in t) and 0<=t.seat<4 and 1<=t.slot<=3 and (
        1<=t.epoch<=15 and 0<=t.lamp<2 and 1<=t.grant<=15)


def verify(packet,pins):
    # Both records must name exactly the same subject, challenge and effect.
    ticket,reply=packet
    data=read(ticket,pins["reader"])
    lamp=LAMPS.index(data["lamp"])
    t=Tag(tuple(map(route,range(4))).index(data["address"]),data["slot"],
          data["binding"],lamp,data["grant"])
    need(valid_tag(t),"tag bounds")
    info=descriptor(t,pins["roster"])
    need(CAN(data)==CAN(dict(kind="seat.ticket/1",**info)),"unrecognized question")
    msg=read(reply,info["module"])
    need(CAN(msg)==CAN(ask(t,ticket,pins["roster"])),"mismatched reply")
    return t


class Board:
    """Delivery addresses are hints. Routing mistakes confer nothing."""
    def __init__(self):
        self.queue=[]
    def send(self,packet):
        self.queue.append(packet)
    def deliver(self,i,reader,pins,destination,lamp,cut="complete"):
        try:
            tag=verify(self.queue[i],pins)
        except (ValueError,KeyError,IndexError,TypeError):
            return False
        return reader.commit(destination,ASK,lamp,offer=tag,cut=cut)


def create():
    subjects=models()
    reader_key=Ed25519PrivateKey.generate()
    keys=[[Ed25519PrivateKey.generate() for _ in group] for group in subjects]
    roster=[[dict(issuer=name(key),model=digest(subjects[i][j]),agent=agent(i,j+1))
             for j,key in enumerate(group)] for i,group in enumerate(keys)]
    pins=dict(reader=name(reader_key),roster=roster)
    mail={}
    r=Reader()
    def fresh(label,s,l):
        tag=active(s,r.word(s),l)
        need(tag is not None,"no ticket before a durable grant")
        key=keys[s][tag.slot-1]
        ticket=issue(reader_key,dict(kind="seat.ticket/1",**descriptor(tag,roster)))
        # This source bridge observes only the measured local output. A
        # sustained high across issuance must first return to low.
        sampler=RequestEdge()
        sampler.open(tag)
        raw=subjects[s][tag.slot-1]
        pulse=[sampler.sample(emitter.forward(raw,x)) for x in [(1,0),(0,0),(1,0),(1,0)]]
        need(pulse==[None,None,tag,None],"qualified edge")
        reply=issue(key,ask(pulse[2],ticket,roster))
        mail[label]=[ticket,reply]
    for s in range(4):
        r.commit(s,PAIR,slot=1)
        for l in range(2):
            r.commit(s,RENEW,l)
            fresh(OWNERS[s]+" "+LAMPS[l]+" G1",s,l)
    r.commit(1,RENEW)
    fresh("River amber G2",1,0)
    for slot in [2,1,3]:
        r.commit(1,PAIR,slot=slot)
        r.commit(1,RENEW)
        fresh("River amber binding "+str(r.word(1).epoch),1,0)
    return pins,mail


def load():
    return tuple(floor.strict_json_loads((HERE/"evidence"/f).read_bytes())
                 for f in ("reader.json","mail.json"))


def exercise():
    pins,mail=load()
    subjects=models()
    for i,group in enumerate(pins["roster"]):
        for j,slot in enumerate(group):
            need(slot["model"]==digest(subjects[i][j]) and slot["agent"]==agent(i,j+1),"enrollment")
    need(len(set(m["issuer"] for g in pins["roster"] for m in g))==12,"key reuse")
    packets=list(mail.values())
    tags=[verify(pair,pins) for pair in packets]
    need(len(packets)==len(set(tags))==12,"mail population")
    for i,j in itertools.product(range(12),repeat=2):
        r=Reader()
        current=tags[j]
        r.commit(current.seat,PAIR,slot=current.slot)
        for _ in range(1,current.epoch):
            r.commit(current.seat,PAIR,slot=current.slot)
        for _ in range(current.grant):r.commit(current.seat,RENEW,current.lamp)
        prev=r.words[:]
        wire=Board()
        wire.send(packets[i])
        ok=wire.deliver(0,r,pins,current.seat,current.lamp)
        need(ok==(i==j),"wrong destination, generation or issuer")
        if not ok:need(prev==r.words,"denial changed state")
        if ok:need(not wire.deliver(0,r.reboot(),pins,current.seat,current.lamp),"duplicate")
        wire.send((packets[i][0],packets[j][1]))
        try:verify(wire.queue[1],pins)
        except ValueError:need(i!=j,"valid pair rejected")
        else:need(i==j,"wrong pair accepted")
    print("PASS 12 signed exchanges, 144 ticket/reply combinations, 144 deliveries, 12 duplicate reboots.")
    return pins,mail


if __name__=="__main__":
    if sys.argv[1:]==["--initialize"]:
        values=create()
        path=HERE/"evidence"
        path.mkdir(exist_ok=False)
        for fname,val in zip(("reader.json","mail.json"),values):
            with (path/fname).open("xb") as stream:stream.write(CAN(val)+b"\n")
    exercise()
