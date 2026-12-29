"""Keep each signed observation with the enrollment that owned its turn."""
import hashlib,json,secrets,copy
import lampname_keys as keys,lampname_capture as cap,lampname_delivery as delivery
from lampname_root import HERE,ROOT as FIRST,need,text,sha,digest,save,Path,sys,tempfile,previous_run
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
ROOT=FIRST.parent/"socket-01"
OLD_SHA="deaee82d346e730df69716080950c27c434c30895be7467c8a84daf3a4f2fa92"
SOURCE="bb90fc23d5b2c4272c802d685ed8af078a334a99"
# Existing test cases. Fresh challenges and fresh keys in the live comparison.
ORDER=("1/one","2/one","1/dark","1/short","1/fresh","2/normal","1/normal","1/other","1/veto")
DOMAIN=b"PECAN/seat-history/v1\x00"
def read(p):return json.loads(p.read_bytes())
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")
def fingerprint(x):return hashlib.sha256(canonical(x)).hexdigest()
def verify(pin,body,sig):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pin)).verify(bytes.fromhex(sig),body)
        return True
    except (ValueError,InvalidSignature):return False

def legacy():
    public=FIRST/"enrollment/public.json"
    need(sha(public)==OLD_SHA,"different signed collection")
    rows=keys.add_twins(FIRST,keys.capture(FIRST))
    pub=read(public);_,pairs,spares=delivery.packet_store(rows,pub)
    pins=pub["pins"];items=[];controls=[]
    for k,r in rows.items():
        item=dict(name=k,nonce=r["nonce"],target=r["target"],id=r["id"],packets=[])
        for w,msg in enumerate(r["local"],1):
            body,sig=pairs[k,w]
            need(keys.encode(msg).hex()==body and verify(pins[w-1],bytes.fromhex(body),sig),"old receipt")
            item["packets"].append([body,sig])
        items.append(item)
    for w in (1,2):
        name=f"{w}/one";old,sig=pairs[name,w];other,alt=spares[w]
        oldpin=pins[w-1];newpin=pub["replacements"][str(w)][0];data=bytes.fromhex(old)
        need(old==other and sig!=alt and oldpin!=newpin,"identical-input fixture")
        results=[[verify(pin,data,s) for s in (sig,alt)] for pin in (oldpin,newpin)]
        need(results==[[True,False],[False,True]],"same bytes")
        controls.append(dict(w=w,body=old,old=sig,new=alt,prior=oldpin,spare=newpin,checks=results))
    payload=dict(commit=SOURCE,sha256=OLD_SHA,pins=pins,records=items,controls=controls)
    need(len(items)==1790 and len(pairs)==1932 and len(set(x["nonce"] for x in items))==1790,"history")
    return payload

def capture(out,turns=None):
    items=list(previous_run.cases())
    if turns is None:turns=cap.challenges(items)
    with tempfile.TemporaryDirectory(prefix="lamp-issuance-") as t:
        result=cap.run(Path(t)/"pins",items,turns)
        selected={k:result[k] for k in ORDER}
        need(all(len(r["local"])==2 for r in selected.values()),"test windows")
        save(out/"inputs.json",dict(nonces=turns,selected=selected))
    return selected
def material(out):
    src=read(out/"inputs.json");sel=src["selected"]
    cap.check(src["nonces"],1788)
    old=keys.capture(FIRST)
    need(tuple(sel)==ORDER,"cases")
    for k,v in sel.items():
        nonce=v["nonce"]
        need(nonce==src["nonces"][v["id"]] and v["target"]==old[k]["target"] and len(v["local"])==2,"turn")
        for i,m in enumerate(v["local"]):
            n,w,l,code=keys.unpack(m)
            need(n==int(nonce,16) and w==v["target"] and l==i+1 and
                 code==keys.unpack(old[k]["local"][i])[3],"source mismatch")
    return sel

def signed(private,entry):
    return dict(body=entry,signature=private.sign(DOMAIN+canonical(entry)).hex())
def publish(out):
    # The observer service and household owner are independent roles.
    # This is a simulation of local enrollment, not an external publication.
    prior=legacy();frames=material(out)
    owner=Ed25519PrivateKey.generate();reader=Ed25519PrivateKey.generate()
    old,b,new=keys.Lamp(1),keys.Lamp(2),keys.Lamp(1)
    anchors=dict(owner=keys.public(owner),reader=keys.public(reader),legacy=fingerprint(prior))
    pin0,pin1,pinb=old.pin(),new.pin(),b.pin()
    events=[]
    def append(kind,**data):
        head=fingerprint(events[-1]) if events else anchors["legacy"]
        event=dict(seq=len(events),previous=head,kind=kind,**data)
        events.append(signed(owner if kind in ("pair","replace") else reader,event))
    append("pair",pins=[pin0,pinb])
    controls={}
    for t,k in enumerate(ORDER):
        v=frames[k];nonce=v["nonce"]
        append("open",nonce=nonce,target=v["target"],case=k,epoch=int(t>3))
        def report(unit,msg):
            sig=unit.issue(msg)
            append("receive",packet=keys.encode(msg).hex(),sig=sig)
        if t==3:
            # A is gone. Keep B's response, cancel the incomplete pair
            # and switch enrollment at a single owner-approved boundary.
            report(b,v["local"][1])
            del old
            append("replace",slot=1,was=pin0,now=pin1,aborted=nonce,epoch=1)
            # Counterfactual claims are kept outside the journal.
            for name in (ORDER[0],ORDER[3]):
                msg=frames[name]["local"][0]
                controls[name]=dict(packet=keys.encode(msg).hex(),sig=new.issue(msg))
        else:
            units=[new if t>3 else old,b]
            for i in ([0,1] if t%2==0 else [1,0]):report(units[i],v["local"][i])
            del units
    anchors.update(count=len(events),head=fingerprint(events[-1]))
    save(out/"anchor.json",anchors);save(out/"events.json",events);save(out/"controls.json",controls)
    print("Commissioned three test modules. Retained public records only.")

def audit(anchor,events,prior,frames):
    need(anchor["legacy"]==fingerprint(prior),"legacy changed")
    need(len(events)==anchor["count"],"missing or appended history")
    head=anchor["legacy"];roster=None;active=None;epoch=0
    turns={};retired=set();used={v["nonce"] for v in prior["records"]}
    for i,event in enumerate(events):
        need(set(event)=={"body","signature"},"schema")
        e=event["body"];kind=e["kind"]
        need(e["seq"]==i and e["previous"]==head,"order or parent")
        authority=anchor["owner" if kind in ("pair","replace") else "reader"]
        need(verify(authority,DOMAIN+canonical(e),event["signature"]),"authorization")
        if kind=="pair":
            need(i==0 and roster is None,"genesis")
            roster=e["pins"][:];keys.enroll(roster)
        elif kind=="open":
            n=e["nonce"];w=e["target"];case=e["case"]
            need(roster and not active and n not in used and e["epoch"]==epoch,"open")
            need(w in (1,2) and frames[case]["nonce"]==n and frames[case]["target"]==w,"input")
            active=dict(case=case,nonce=n,target=w,epoch=epoch,pins=roster[:],packets={},status="pending",seq=i)
            turns[n]=active;used.add(n)
        elif kind=="receive":
            need(active is not None,"no live turn")
            msg=bytes.fromhex(e["packet"]);parsed=keys.decode(msg)
            need(parsed is not None,"malformed packet")
            n,w,l,code=parsed
            need(n==int(active["nonce"],16) and w==active["target"] and l not in active["packets"],"binding")
            need(verify(active["pins"][l-1],msg,e["sig"]),"wrong generation")
            need(msg==keys.encode(frames[active["case"]]["local"][l-1]),"optical record")
            active["packets"][l]=dict(body=e["packet"],sig=e["sig"],code=code,seq=i)
            if len(active["packets"])==2:
                active["status"]="matched" if (active["packets"][w]["code"]==9 and active["packets"][3-w]["code"]==0) else "no match"
                active=None
        elif kind=="replace":
            j=e["slot"]-1
            need(roster and j in (0,1) and roster[j]==e["was"] and e["epoch"]==epoch+1,"stale transition")
            need(e["now"] not in retired and e["now"] not in roster,"key reuse")
            need(e["aborted"]==(active["nonce"] if active else None),"cutover")
            if active:active["status"]="cancelled";active=None
            retired.add(roster[j]);roster[j]=e["now"];keys.enroll(roster);epoch+=1
        else:need(False,"unknown event")
        head=fingerprint(event)
    need(head==anchor["head"] and not active,"untrusted tip or pending")
    return list(turns.values()),roster

def prove(base):
    prior=legacy();frames=material(base);anchor=read(base/"anchor.json")
    events=read(base/"events.json");controls=read(base/"controls.json")
    turns,now=audit(anchor,events,prior,frames)
    need(len(turns)==9 and [v["case"] for v in turns]==list(ORDER),"turn list")
    old=turns[0]["pins"]
    need(now[0]!=old[0] and now[1]==old[1],"B continuity")
    need([r["status"] for r in turns]==["matched","matched","no match","cancelled","matched","matched","matched","no match","no match"],"cases")
    need(list(turns[3]["packets"])==[2],"partial record")
    for i in (0,3):
        r=turns[i];c=controls[r["case"]];p=bytes.fromhex(c["packet"])
        need(keys.decode(p)[:3]==(int(r["nonce"],16),r["target"],1),"context")
        need(verify(now[0],p,c["sig"]) and not verify(r["pins"][0],p,c["sig"]),"counterclaim")
        if i==0:need(c["packet"]==r["packets"][1]["body"],"same statement")
    bad={}
    for label in ("truncate","remove","reorder","replace-sig","replace-key","wrong-owner","wrong-head","after-last"):
        ev=copy.deepcopy(events);ref=anchor.copy()
        if label=="truncate":ev=ev[:-1]
        elif label=="remove":ev.pop(3)
        elif label=="reorder":ev[2],ev[3]=ev[3],ev[2]
        elif label=="replace-sig":ev[2]["body"]["sig"]=controls[ORDER[0]]["sig"]
        elif label=="replace-key":ev[0]["body"]["pins"][0]=now[0]
        elif label=="wrong-owner":ref["owner"]=now[0]
        elif label=="wrong-head":ref["head"]=fingerprint(events[-2])
        else:ev.append(events[2])
        try:audit(ref,ev,prior,frames)
        except ValueError as err:bad[label]=str(err)
        else:need(False,("failed integrity check",label))
    return dict(prior=prior,anchor=anchor,events=events,turns=turns,controls=controls,checks=bad)
if __name__=="__main__":
    out=Path(sys.argv[1]).resolve();out.mkdir()
    capture(out);publish(out);x=prove(out)
    print("PASS 1932 prior reports, both spare comparisons,",len(x["events"]),"journal events,",len(x["checks"]),"change controls")
