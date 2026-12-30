"""Compare every display pixel and sign only the challenge released by the chip."""
from derive import *
import json,struct,subprocess as sp,base64,datetime
from font import glyphs,unpack_display
sys.path.insert(0,str(OLD))
from frames import Test,trust,digest,canonical,ref,b64,OK
from test_vectors import signer
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

def statement(pk,mode):
    # Fixed public display examples. The credentials are new ephemeral keys.
    turn=0xffffffff if mode==26 else 22 if mode==25 else 21
    issued=1800000000
    return dict(account=ref('fixture account'),action='PECAN.reopen-one-review.v1',
        aperture='amber-lamp-v1',credential=b64(digest(pk)),endpoint='house/desk/amber',
        execution='NONE',expires=issued+120,instance=b64(bytes(16)),issued=issued,
        model='504543414e2d454d4245522d31e13124',nonce=b64(__import__('os').urandom(32)),
        origin='http://localhost:41725',owner=b64(bytes(32)),refusal=ref('another hold' if mode==25 else 'owner refusal'),
        rp='localhost',slot=turn,subject=ref('visible light'),tip=ref('latest receipt'))

def expected(m):
    assert m['action']=='PECAN.reopen-one-review.v1' and m['execution']=='NONE'
    assert m['endpoint']=='house/desk/amber' and m['aperture']=='amber-lamp-v1'
    end=datetime.datetime.fromtimestamp(m['expires'],datetime.timezone.utc).strftime('%H:%M:%S UTC')
    def identity(name):
        h=m[name].split(':')[1].upper()
        return [h[:32],h[32:]]
    lines=['PECAN / OWNER     EMBER E1.31.24',m['model'].upper(),'ALLOW ONE REVIEW','',
           '       DESK / AMBER LAMP','      NO BLINK / NO SPEND','TURN '+str(m['slot']),'UNTIL '+end,
           'REFUSAL / SHA-256',*identity('refusal'),'ACCOUNT / SHA-256',*identity('account'),
           'LOCALHOST / PORT '+m['origin'].split(':')[-1],'  CHECK / PRESS OK / THEN TAP']
    assert len(lines)==16 and max(map(len,lines))==32
    return [s.ljust(32) for s in lines]

def decode(bitmap):
    assert len(bitmap)==3072
    lookup={v:k for k,v in glyphs().items()}
    bits=''.join(format(b,'08b') for b in bitmap)
    bits=unpack_display(bits)
    rows=[]
    for y in range(16):
        line=''
        for x in range(32):
            base=y*8*192+x*6
            block=[bits[base+i*192:base+i*192+6] for i in range(8)]
            assert all(char[5]=='0' for char in block)
            line+=lookup[bytes(int(s[:5],2) for s in block)]
        rows.append(line)
    return rows

def reply(key,m,challenge,mode):
    # Negative control: a response for another action / prior approval.
    if mode==19:challenge=digest(canonical(dict(m,execution='BLINK')))
    if mode==27:challenge=digest(canonical(dict(m,slot=22)))
    if mode==28:challenge=digest(canonical(dict(m,refusal=ref('other refusal'))))
    origin=m['origin'] if mode!=29 else 'http://localhost:41625'
    client=json.dumps(dict(type='webauthn.get',challenge=b64(challenge),origin=origin,
                    crossOrigin=False),separators=(',',':')).encode()
    auth=digest(m['rp'].encode())+bytes([1 if mode==30 else 5])+int(7).to_bytes(4,'big')
    sig=key.sign(auth+digest(client),ec.ECDSA(hashes.SHA256()))
    return Test(bytes(316),client,auth,sig,0,command=2 if mode==31 else 1).pack()[-320:]

NAMES=['Fresh review','First pixel wrong','Last pixel wrong','No frame receipt','Premature receipt',
       'Held button','Cancel on OK','Stale during reply','Rewrite after display','Screen lost in verification',
       'Expired at OK','Stop at review','Missing pixel','Reply before OK','Release and press','Screen lost at review',
       'Already used','Slot changed','Repeated counter','Different action','Different key','Reset at OK','History only',
       'Incomplete reply','Expired at review','New decision','Largest turn','Wrong turn','Wrong refusal','Wrong origin',
       'No user verification','Spend command']
NO_KEY={1,2,3,4,5,6,8,10,12,13,16,17,21,22}
STOPPED={7,9,23}
VERIFIED={0,11,14,15,18,24,25,26}
PERMITTED={0,14,25,26}
def lines(p):
    v=p.stdout.readline()
    if not v:raise RuntimeError('chip failed '+p.stderr.read().decode()[-160:])
    return v.decode().strip().split()
def trial(d,mode,priv,pk):
    m=statement(pk,mode);trusted=trust(pk,m)
    view=dict(mode=mode,title=NAMES[mode],turn=m['slot'],frame=False,key=False,verified=False,review=False)
    p=sp.Popen([str(Path(d).resolve()/'obj/Vbefore_tap')],cwd=d,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE)
    try:
        p.stdin.write(struct.pack('<4I',mode,m['issued']+20,7 if mode==18 else 6,0)+trusted.ljust(320,b'\0'))
        p.stdin.flush()
        row=lines(p)
        if row[0]=='FRAME':
            bitmap=bytes.fromhex(row[2])
            actual=decode(bitmap)
            assert actual==expected(m),[(i,a,b) for i,(a,b) in enumerate(zip(actual,expected(m))) if a!=b]
            view.update(frame=True,displayTicks=int(row[1]),frameHash=digest(bitmap).hex(),pixels=bitmap.hex())
            row=lines(p)
        if row[0]=='KEY':
            assert view['frame'] and mode not in NO_KEY
            challenge=bytes.fromhex(row[1])
            assert challenge==digest(canonical(m))
            view['key']=True
            # The only signing operation happens after observing exact pixels and challenge.
            p.stdin.write(reply(signer()[0] if mode==20 else priv,m,challenge,mode))
            p.stdin.flush()
            row=lines(p)
        if row[0]=='HELD':
            assert mode in (NO_KEY|STOPPED)
            view['pixelsSent']=int(row[1])
        else:
            assert row[0]=='DONE' and mode not in (NO_KEY|STOPPED)
            result,ticks,valid,one,two,stack=map(int,row[1:])
            assert result=={19:3,20:6,27:3,28:3,29:3,30:5,31:1}.get(mode,OK)
            assert not two and one==(mode in PERMITTED) and valid==(mode in VERIFIED)
            view.update(result=result,totalTicks=ticks,verified=bool(valid),review=bool(one),stack=stack)
        assert view['key']==(mode not in NO_KEY)
        assert p.wait(timeout=15)==0
        print(mode,NAMES[mode],int(view['frame']),int(view['key']),int(view['verified']),int(view['review']),flush=True)
        return view
    finally:
        if p.poll() is None:p.kill();p.wait()
        for f in (p.stdout,p.stderr,p.stdin):f.close()

def run(d,record=False):
    pins()
    signing,pk=signer()
    frames={};traces=[]
    for mode in range(len(NAMES)):
        r=trial(d,mode,signing,pk)
        if r['frame']:frames[r['frameHash']]=r.pop('pixels')
        traces.append(r)
    assert len(frames)==3
    target=L/'evidence.json'
    if record:
        with target.open('x') as h:json.dump(dict(frames=frames,traces=traces),h,indent=2)
    saved=json.loads(target.read_bytes())
    assert frames==saved['frames']
    def stable(row):return {k:v for k,v in row.items() if k not in ('displayTicks','totalTicks','stack')}
    assert list(map(stable,saved['traces']))==list(map(stable,traces))
    print('PASS 32 scenarios, three exact displays, one review maximum, zero spends')
if __name__=='__main__':run(sys.argv[1],'--record' in sys.argv)
