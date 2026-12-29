"""Trusted commissioning fixture. No private key or key seed is serialized."""
from lampname_root import *
import lampname_capture as cap
import secrets,json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from cryptography.exceptions import InvalidSignature

# 16 bytes of message type and version, an eight-byte reader name,
# 16 bytes of challenge and nine bits in a two-byte unsigned field.
DOMAIN=b'PECAN:blink:v01\x00'
READER=b'READER01'
PREFIX=DOMAIN+READER
SIZE=len(PREFIX)+18

def unpack(statement):
    n=int(statement,16)
    need(0<=n<1<<137,"noncanonical statement")
    return (n>>9,(n>>7)&3,(n>>5)&3,n&31)
def encode(statement):
    turn,w,s,code=unpack(statement)
    need(turn and w in (1,2) and s in (1,2),"illegal context")
    return PREFIX+turn.to_bytes(16,"big")+bytes((w,32*s+code))
def decode(body):
    if len(body)!=SIZE or body[:-18]!=PREFIX:return None
    nonce=int.from_bytes(body[-18:-2],"big")
    w,s,o=body[-2],body[-1]>>5,body[-1]&31
    return (nonce,w,s,o) if nonce and w in (1,2) and s in (1,2) else None
def public(key):return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def enroll(pins):
    need(len(pins)==2 and len(set(pins))==2,"two distinct enrollments required")
    return tuple(Ed25519PublicKey.from_public_bytes(bytes.fromhex(x)) for x in pins)

class Lamp:
    """Test stand for a dedicated signing port with a fixed hardware name."""
    def __init__(self,slot):
        self._slot=slot
        self._key=Ed25519PrivateKey.generate()
        self._used=set()
    def pin(self):return public(self._key)
    def issue(self,statement):
        nonce,_,source,_=unpack(statement)
        need(source==self._slot and nonce not in self._used,"wrong port or reused challenge")
        self._used.add(nonce)
        return self._key.sign(encode(statement)).hex()
def identify(keys,body,signature):
    if len(signature)!=64 or not decode(body):return 0
    mask=0
    for i,pub in enumerate(keys,1):
        try:pub.verify(signature,body)
        except InvalidSignature:continue
        mask|=i
    return mask
def capture(base):
    folder=base/"pins"
    values=json.loads((folder/"turns.json").read_bytes())
    items=list(previous_run.cases())
    meta=json.loads((folder/"capture.json").read_bytes())
    from edge_results import signature
    need(meta["inputs"]==signature(assemble,{"test.sv":fixture(),"events.txt":vectors(items,values)}),"origin circuit")
    need(meta["trace"]==sha(folder/"origin.txt"),"origin log")
    raw=text(folder/"origin.txt")+text(previous.ROOT/"trials/output.txt")
    return cap.parse(raw,items,values)
def twins(out,nonce):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="twins-") as tmp:
        d=Path(tmp)
        names=["gleam_receipt.sv","lampname.sv","lampname_twins.sv"]
        for n in names:(d/n).write_bytes((HERE/n).read_bytes())
        (d/"twins.txt").write_text("\n".join(nonce)+"\n")
        execute(d,"iverilog","-g2012","-s","lampname_twins","-o","sim",*names)
        s=execute(d,"vvp","sim")
        (out/"twins.txt").write_text(s)
        save(out/"input.json",dict(nonce=nonce,source={n:sha(HERE/n) for n in names}))
def add_twins(base,rows):
    d=base/"twins";m=json.loads((d/"input.json").read_bytes())
    need(m["source"]=={n:sha(HERE/n) for n in ("gleam_receipt.sv","lampname.sv","lampname_twins.sv")},"twin source")
    raw=[l.split() for l in text(d/"twins.txt").splitlines() if l.startswith("twin ")]
    for w,line in enumerate(raw,1):
        _,card,a,b=line;nonce=m["nonce"][w-1]
        need(int(card)==w and all(unpack(n)==(int(nonce,16),w,j,9) for j,n in enumerate((a,b),1)),"equal-word control")
        rows[f"{w}/twins"]=dict(id=len(rows),target=w,arm=1,request=1,nonce=nonce,local=[a,b])
    cap.check([r["nonce"] for r in rows.values()],1790)
    return rows
def provision(out,rows):
    out.mkdir()
    units=[Lamp(1),Lamp(2)];pins=[x.pin() for x in units];enroll(pins)
    records={}
    for k,r in rows.items():
        if r["local"]:
            records[k]=[u.issue(msg) for u,msg in zip(units,r["local"],strict=True)]
    # Alternate commissioning: a replacement with the same printed name.
    spare={}
    for w in (1,2):
        other=Lamp(w)
        spare[str(w)]=[other.pin(),other.issue(rows[f"{w}/one"]["local"][w-1])]
    save(out/"public.json",dict(reader=READER.hex(),pins=pins,replacements=spare,receipts=records))
    print(len(records)*2,"origin signatures and two replacements. Public records only.")
def provision_once(base):
    twins(base/"twins",cap.challenges([1,2]))
    provision(base/"enrollment",add_twins(base,capture(base)))
if __name__=="__main__":provision_once(Path(sys.argv[1]).resolve())
