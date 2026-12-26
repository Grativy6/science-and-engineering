"""Book of PEACHES fixture adapter. No production keys or devices."""
from pathlib import Path
from itertools import product
import sys,secrets,base64
from household import AGENTS,LAMPS,decide
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"still-cinder"))
from lineage import load,validate,need,Cinder,encode,digest,CAN,floor,name,Ed25519PrivateKey
from port import attested,read_sessions
from identity import source,emitter,MEDIA,CLAIMED,VALID

RULE=floor.derive_rubric_id("text/markdown",(HERE/"rubric.md").read_bytes().replace(b"\r\n",b"\n"))


def actors():
    pin,steps=load()
    records=validate(pin,steps)
    enrolled,packets=read_sessions()
    def cinder(path):
        a=Cinder()
        for cue in path:a.learn(cue)
        need(digest(a.raw)==records[path]["after"],"weights")
        return a.raw,attested(pin,steps,enrolled,path,packets[path])
    def toy(role,raw):
        return raw,"fixture-"+role+"-"+digest(raw)
    seats=[cinder("AB"),toy("juniper",source("juniper.json")),
           toy("hazel",encode(dict(hidden=[[3,0,0],[0,2,0]],readout=[1,-1,-1]))),
           toy("pip",encode(dict(hidden=[[1,1,0],[0,1,0]],readout=[2,1,-1]))),
           cinder("BA")]
    need(seats[0][0]==seats[4][0] and seats[0][1]!=seats[4][1],"twin histories")
    return seats


def request(port,challenge,actor):
    raw,history=actor
    return dict(kind="pecan.house.request/1",house="H1",port=port,
                subject=AGENTS[port//2],checkpoint=history,model=digest(raw),
                action="blink",lamp=LAMPS[port%2],count=1,ticket="G1",challenge=challenge)


def create():
    # Fresh, independent fixture identities. The classroom pins never issue household grants.
    pins=[]
    stamps=[]
    for role,actor in enumerate(actors()):
        key=Ed25519PrivateKey.generate()
        need(emitter.forward(actor[0],(1,0)) and not emitter.forward(actor[0],(0,0)),"synthetic trigger")
        for color in (0,1):
            port=2*role+color
            challenge=secrets.token_hex(32)
            data=request(port,challenge,actor)
            body=floor.prepare_unsigned_stamp(public_key=key.public_key().public_bytes_raw(),
                declaration=CAN(data),media_type=MEDIA,claimed_at=CLAIMED,
                nonce=secrets.token_bytes(32),rubric_id=RULE)
            st=floor.prepare_floor_stamp(body,key.sign(floor.issuer_signature_message(body)))
            pins.append(dict(issuer=name(key),challenge=challenge,stamp=st["stamp_id"]))
            stamps.append(st)
    return pins,stamps


def classify(port,pin,stamp,actor):
    # The caller of this function is the independent port checker. All facts
    # defining the expected context arrive from its trusted side.
    if floor.verify_floor_stamp(stamp)["status"]!=VALID: return 0
    if stamp["issuer"]["issuer_id"]!=pin["issuer"] or stamp["rubric_id"]!=RULE: return 0
    decl=stamp["declaration"]
    raw=base64.urlsafe_b64decode(decl["bytes"]+"="*(-len(decl["bytes"])%4))
    if decl["media_type"]!=MEDIA or raw!=CAN(request(port,pin["challenge"],actor)): return 0
    if stamp["stamp_id"]!=pin["stamp"]: return 0
    return 1<<port


def read():
    return [floor.strict_json_loads((HERE/"evidence"/f).read_bytes()) for f in ("ports.json","requests.json")]


def audit():
    pins,stamps=read()
    seats=actors()
    need(len(pins)==len(stamps)==10 and len(set(p["issuer"] for p in pins))==5,"fixture count")
    need(len(set(p["stamp"] for p in pins))==len(set(p["challenge"] for p in pins))==10,"unique")
    good=wrong=0
    for i,j in product(range(10),repeat=2):
        bit=classify(i,pins[i],stamps[j],seats[i//2])
        need(bit==(1<<i if i==j else 0),"crossed offer")
        good+=int(bool(bit));wrong+=int(not bit)
    # For each live pair, only its own approved packet may spend it.
    hits=0
    from household import GRANT
    for i,j in product(range(10),repeat=2):
        rev=int(i>=8)
        armed=decide(4*rev,op=GRANT,target=i).word
        move=decide(armed,classify(j,pins[j],stamps[j],seats[j//2]))
        need(move.winner==(i if i==j else -1),"crossed grant")
        if i!=j:need(move.word==armed,"collateral change")
        hits+=int(move.winner!=-1)
    print("PASS 100 stamp/port pairs:",good,"matched,",wrong,"refused. 100 grant/offer pairs:",hits,"starts.")


if __name__=="__main__":
    if sys.argv[1:]==["--initialize"]:
        payloads=create()
        (HERE/"evidence").mkdir(exist_ok=False)
        for f,payload in zip(("ports.json","requests.json"),payloads):
            with (HERE/"evidence"/f).open("xb") as stream:stream.write(CAN(payload)+b"\n")
    audit()
