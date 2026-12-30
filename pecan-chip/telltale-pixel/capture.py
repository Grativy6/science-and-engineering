"""Recover display bits from a fresh build of Before the Tap. No sign request."""
from pathlib import Path
import json, struct, subprocess as sp, sys, tempfile
ROOT=Path(__file__).resolve().parent
BOARD=ROOT.parent/'before-the-tap'
sys.path.insert(0,str(BOARD))
import replay
assert Path(replay.__file__).resolve()==BOARD/'replay.py'
from test_board import decode, expected, signer, statement, trust, ref

def capture():
    replay.check()
    public=signer()[1]  # Ephemeral public half only. The key is never asked.
    base=statement(public,0)
    out={}
    with tempfile.TemporaryDirectory(prefix='pecan-glance-') as td:
        d=Path(td)
        p=sp.run(['bash',BOARD/'build.sh',d],cwd=BOARD,text=True,capture_output=True,timeout=300)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-1000:])
        for turn in (21,22,4294967295):
            for hold in ('A','B'):
                n=f'{turn}{hold}'
                choice=dict(base,slot=turn,refusal=ref('owner refusal' if hold=='A' else 'another hold'))
                out[n]=run(d,public,choice,n)
        out['outside']=run(d,public,dict(base,slot=22,refusal=ref('another hold'),
            origin='http://localhost:41726'),'outside')
    old=json.loads((BOARD/'evidence.json').read_bytes())
    assert {out[k] for k in ['21A','22B','4294967295A']}==set(old['frames'].values())
    return out

def run(d,public,m,n):
    # Stock mode 3 withholds the panel receipt. Finish before any key prompt.
    bank=trust(public,m)
    assert len(bank)==316
    data=struct.pack('<4I',3,m['issued']+20,6,0)+bank.ljust(320,b'\0')
    p=sp.run([d/'obj/Vbefore_tap'],cwd=d,input=data,capture_output=True,timeout=30,check=True)
    first,last=p.stdout.decode().splitlines()
    event,tick,bitmap=first.split()
    assert event=='FRAME' and last=='HELD 24576 1' and 'KEY' not in p.stdout.decode()
    assert decode(bytes.fromhex(bitmap))==expected(m)
    print('PASS',n, event,tick,last,flush=True)
    return bitmap
if __name__=='__main__':
    target=ROOT/'frames.json'
    got=capture()
    if sys.argv[1:]==['--record']:
        with target.open('x',encoding='ascii') as f:json.dump(got,f,indent=2)
    assert got==json.loads(target.read_bytes())
    print('PASS seven actual scans, three old frames reproduced, no authentication prompt')
