"""Disposable public Floor evidence for a frozen household and two transitions.
The separate trust anchor is the output dock and its pre-enrolled physical ports.
"""
from pathlib import Path
import sys,secrets,base64,itertools,sqlite3,tempfile
from contextlib import closing
from dock import HERE,Image,HOME,Tag,ASK,active,unpack,OWNERS
from backplane import models,route,agent,need,digest,CAN,MEDIA,CLAIMED,floor,VALID,Ed25519PrivateKey,name
from desk import PAGES

RULE=floor.derive_rubric_id("text/markdown",(HERE/"rubric.md").read_bytes().replace(b"\r\n",b"\n"))


def signed(key,obj):
    u=floor.prepare_unsigned_stamp(public_key=key.public_key().public_bytes_raw(),declaration=CAN(obj),
            media_type=MEDIA,nonce=secrets.token_bytes(32),rubric_id=RULE,claimed_at=CLAIMED)
    return floor.prepare_floor_stamp(u,key.sign(floor.issuer_signature_message(u)))


def checked(st,pin):
    need(floor.verify_floor_stamp(st)["status"]==VALID,"Floor")
    need(st["issuer"]["issuer_id"]==pin and st["rubric_id"]==RULE and
         st["declaration"]["media_type"]==MEDIA,"issuer or profile")
    text=st["declaration"]["bytes"]
    raw=base64.urlsafe_b64decode(text+"="*(-len(text)%4))
    obj=floor.strict_json_loads(raw)
    need(CAN(obj)==raw,"canonical payload")
    return obj


def directory():
    table=models()
    return [dict(address=route(i),owner=owner,page=PAGES[i],bookmark_model=digest(table[i][0]),
                 profiles=[dict(agent=agent(i,j+1),model=digest(m)) for j,m in enumerate(table[i])])
            for i,owner in enumerate(OWNERS)]


def snap(s,pins,records):
    need(s.frozen and s.fence!=255,"not frozen")
    return dict(kind="freeze/1",house="H1",generation=s.generation,from_port=s.source,
                to_port=1-s.source,roster=digest(CAN(pins)),directory=records,
                words=list(s.bank(s.source)))


def ack(s,stamp):
    return dict(kind="accept/1",house="H1",generation=s.generation+1,
                port=1-s.source,manifest=stamp["stamp_id"])


def validate_install(s,pins,source_dir,dest_dir,receipts):
    if not s.frozen or s.fence==255:return False
    manifest,receipt=receipts
    if CAN(source_dir)!=CAN(dest_dir) or s.a!=s.b:return False
    try:
        return (CAN(checked(manifest,pins["readers"][s.source]))==CAN(snap(s,pins,source_dir))
                and CAN(checked(receipt,pins["readers"][1-s.source]))==CAN(ack(s,manifest)))
    except (ValueError,KeyError):return False


def context(pins,g,tag):
    return dict(house="H1",generation=g,port=g%2,reader=pins["readers"][g%2],
                tag=list(tag),action="blink-once")


def verify_packet(pins,packet):
    ticket,reply=packet
    q=checked(ticket,ticket["issuer"]["issuer_id"])
    g=q["generation"]
    need(type(g) is int and 0<=g<=127,"generation")
    tag=Tag(*q["tag"])
    need(all(type(i) is int for i in tag) and tag.seat in range(4) and tag.slot in (1,2,3)
         and tag.lamp in (0,1) and tag.epoch in range(1,16) and tag.grant in range(1,16),"range")
    c=context(pins,g,tag)
    need(ticket["issuer"]["issuer_id"]==c["reader"] and
         CAN(q)==CAN(dict(kind="ticket/1",**c)),"question")
    req=checked(reply,pins["modules"][tag.seat][tag.slot-1])
    need(CAN(req)==CAN(dict(kind="request/1",ticket=ticket["stamp_id"],**c)),"answer")
    return g,tag


def issue():
    new=Ed25519PrivateKey.generate
    rs=[new(),new()]
    ms=[[new() for _ in range(3)] for _ in range(4)]
    pins=dict(readers=list(map(name,rs)),modules=[list(map(name,line)) for line in ms])
    s=Image()
    people=directory()
    receipts=[];packets=[]
    for g in range(3):
        # Fresh post-commit examples in each alternative branch. No module
        # inherits its old reply. All three branches begin before any spend.
        row=[]
        for i,w in enumerate(s.bank(s.source)):
            for color in (0,1):
                t=active(i,unpack(w),color)
                if not t:continue
                c=context(pins,g,t)
                q=signed(rs[g%2],dict(kind="ticket/1",**c))
                a=signed(ms[i][t.slot-1],dict(kind="request/1",ticket=q["stamp_id"],**c))
                row.append([q,a])
        packets.append(row)
        if g==2:break
        frozen=s.freeze(g)
        m=signed(rs[g%2],snap(frozen,pins,people))
        for i in range(4):frozen=frozen.stage(g,i)
        need(frozen.a==frozen.b,"incomplete")
        receipt=signed(rs[1-g%2],ack(frozen,m))
        receipts.append([m,receipt])
        s=frozen.install(g)
    return pins,dict(handoffs=receipts,mail=packets)


def load():
    return tuple(floor.strict_json_loads((HERE/"evidence"/f).read_bytes())
                 for f in ("enrollment.json","exchange.json"))


def check():
    pins,d=load()
    need(len(set(pins["readers"]+sum(pins["modules"],[])))==14,"role pins")
    directory_a=directory()
    evidence=d["handoffs"]
    # Actual close and reopen of a separate staged directory. The SQLite
    # files below are test stand-ins, separate from the gate selector.
    s=Image()
    with tempfile.TemporaryDirectory(prefix="rooms-") as td:
        for g in range(2):
            f=s.freeze(g)
            target=Path(td)/f"target-{g}.sqlite"
            with closing(sqlite3.connect(target)) as db:
                db.execute("CREATE TABLE seats (seat INTEGER PRIMARY KEY, card BLOB, word INTEGER)")
                for i in (2,0,3,1):
                    f=f.stage(g,i)
                    db.execute("INSERT INTO seats VALUES (?,?,?)",(i,CAN(directory_a[i]),f.bank(1-f.source)[i]))
                    db.commit()
            with closing(sqlite3.connect(target.as_uri()+"?mode=ro",uri=True)) as db:
                rows=db.execute("SELECT card,word FROM seats ORDER BY seat").fetchall()
            dest=[floor.strict_json_loads(x) for x,_ in rows]
            need(tuple(w for _,w in rows)==HOME,"word mismatch")
            need(validate_install(f,pins,directory_a,dest,evidence[g]),"transfer")
            need(not validate_install(f,pins,directory_a,dest[::-1],evidence[g]),"directory order")
            need(not validate_install(f,pins,directory_a,dest,evidence[1-g]),"wrong generation")
            need(not validate_install(f,pins,directory_a,dest,(evidence[g][0],evidence[1-g][1])),"mixed")
            s=f.install(g)
            need(s.generation==g+1 and s.bank(s.source)==HOME,"selector")
    total=ok=0
    for issued,group in enumerate(d["mail"]):
        for packet in group:
            g,t=verify_packet(pins,packet)
            need(g==issued,"issuance")
            for live,lane in itertools.product(range(3),(0,1)):
                s=Image(2*live,HOME,HOME)
                after,light=s.transact(lane,g,t.seat,ASK,t.lamp,offer=t)
                need(light==(live==issued and lane==live%2),"port and generation")
                if not light:need(after==s,"stale mutation")
                need(not after.transact(lane,g,t.seat,ASK,t.lamp,offer=t)[1],"duplicate")
                total+=1;ok+=light
    need((total,ok)==(108,18),"all six ready lamps")
    print("PASS two signed transfers, four reopened directory rows per transfer, mixed and stale evidence rejected.")
    print("PASS",total,"packet/reader/epoch cases,",ok,"matched, zero duplicate starts.")


if __name__=="__main__":
    if sys.argv[1:]==["--initialize"]:
        pair=issue()
        (HERE/"evidence").mkdir(exist_ok=False)
        for f,v in zip(("enrollment.json","exchange.json"),pair):
            with (HERE/"evidence"/f).open("xb") as out:out.write(CAN(v)+b"\n")
    check()
