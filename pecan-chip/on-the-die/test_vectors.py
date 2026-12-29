"""Local synthetic WebAuthn responses, isolated ephemeral P-256 credentials."""
from frames import *
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

def signer():
    private=ec.generate_private_key(ec.SECP256R1())
    point=private.public_key().public_numbers()
    return private,point.x.to_bytes(32,'big')+point.y.to_bytes(32,'big')

def envelope(pk):
    issued=1800000000
    return dict(account=ref('fixture account'),action='PECAN.reopen-one-review.v1',
        aperture='amber-lamp-v1',credential=b64(digest(pk)),endpoint='house/desk/amber',
        execution='NONE',expires=issued+120,instance=b64(os.urandom(16)),issued=issued,
        model='504543414e2d454d4245522d31e13124',nonce=b64(os.urandom(32)),
        origin='http://localhost:41725',owner=b64(os.urandom(32)),refusal=ref('owner refusal'),
        rp='localhost',slot=21,subject=ref('visible light'),tip=ref('latest receipt'))

def sign(private,m,flags=5,host='localhost',origin=None,cross=False,typ='webauthn.get',count=7):
    client=json.dumps(dict(type=typ,challenge=b64(digest(canonical(m))),
        origin=origin or m['origin'],crossOrigin=cross),separators=(',',':')).encode()
    auth=digest(host.encode())+bytes([flags])+count.to_bytes(4,'big')
    msg=auth+digest(client)
    sig=private.sign(msg,ec.ECDSA(hashes.SHA256()))
    private.public_key().verify(sig,msg,ec.ECDSA(hashes.SHA256()))
    return client,auth,sig

def samples():
    key,pk=signer()
    other,pk2=signer()
    m=envelope(pk)
    def packet(signer=key,body=m,**kwargs):
        return Test(trust(pk,m),*sign(signer,body,**kwargs),now=m['issued']+30,prior=6)
    good=packet()
    yield 'Fresh review',good,OK,1
    yield 'Foreign credential',packet(other),6,0
    yield 'Grant substituted',packet(body=dict(m,execution='BLINK')),3,0
    yield 'Wrong operation',packet(body=dict(m,action='PECAN.spend')),3,0
    yield 'Wrong turn',packet(body=dict(m,slot=22)),3,0
    yield 'Newer refusal',replace(good,trusted=trust(pk,dict(m,refusal=ref('second no')))),3,0
    yield 'Changed tip',replace(good,trusted=trust(pk,dict(m,tip=ref('later tip')))),3,0
    yield 'New challenge',replace(good,trusted=trust(pk,dict(m,nonce=b64(os.urandom(32))))),3,0
    yield 'Changed resident',packet(body=dict(m,model=m['model'][:-2]+'21')),3,0
    yield 'Different owner',packet(body=dict(m,owner=b64(os.urandom(32)))),3,0
    yield 'Different endpoint',packet(body=dict(m,endpoint='house/desk/blue')),3,0
    yield 'Another origin',packet(origin='http://localhost:49151'),3,0
    yield 'Cross origin',packet(cross=True),3,0
    yield 'Wrong ceremony',packet(typ='webauthn.create'),3,0
    yield 'Wrong RP',packet(host='other.invalid'),4,0
    yield 'Touch only',packet(flags=1),5,0
    yield 'No presence',packet(flags=4),5,0
    yield 'Backup flag',packet(flags=13),5,0
    yield 'Short response',replace(good,auth=good.auth[:-1]),2,0
    yield 'Wrong key binding',replace(good,trusted=trust(pk2,m)),6,0
    yield 'Other signature',replace(good,signature=packet(other).signature),6,0
    yield 'Relay asks to spend',replace(good,command=2),1,0
    yield 'Replay',replace(good,flags=14),OK,0
    yield 'Record only',replace(good,flags=13),OK,0
    yield 'UI unsupported',replace(good,flags=4),OK,0
    yield 'Refusal withdrawn',replace(good,flags=8),OK,0
    yield 'Expired',replace(good,now=m['expires']),OK,0
    yield 'Too early',replace(good,now=m['issued']-1),OK,0
    yield 'Repeated counter',replace(good,prior=7),OK,0
    yield 'Counterless pair',replace(packet(count=0),prior=0),OK,1
    yield 'Interrupted',replace(good,trial=1),OK,0
    yield 'Context changed',replace(good,trial=2),OK,0
    yield 'Frozen mail',replace(good,trial=3),OK,1
    yield 'Last veto',replace(good,trial=4),OK,0
    yield 'Late expiry',replace(good,trial=5),OK,0

if __name__=='__main__':
    import sys
    for title,case,status,first in samples():
        r=run(sys.argv[1],case)
        print(title,r,flush=True)
        assert r[0]==status and r[3:]==[int(status==OK),first,0,0],title
