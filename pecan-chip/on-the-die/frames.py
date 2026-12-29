"""Typed test transport. No browser, key enrollment or credential store access."""
from pathlib import Path
from dataclasses import dataclass,replace
import struct,subprocess as sp,base64,json,hashlib,os
L=Path(__file__).resolve().parent
def b64(b):return base64.urlsafe_b64encode(b).decode().rstrip('=')
def unb(s):return base64.urlsafe_b64decode(s+'='*(-len(s)%4))
def digest(b):return hashlib.sha256(b).digest()
def canonical(v):return json.dumps(v,separators=(',',':'),sort_keys=True,ensure_ascii=True).encode()
def ref(name):return 'sha256:'+digest(name.encode()).hex()
def raw(s):
    assert s.startswith('sha256:') and len(s)==71
    return bytes.fromhex(s[7:])
def word(n):return struct.pack('<I',n)
OK=0xa501
@dataclass(frozen=True)
class Test:
    trusted:bytes
    client:bytes
    auth:bytes
    signature:bytes
    now:int
    prior:int=0
    flags:int=12   # bit 0 archive, 1 used, 2 current, 3 independent confirmation
    trial:int=0
    command:int=1
    def pack(self):
        assert len(self.trusted)==316 and len(self.client)<=160 and len(self.auth)<=40 and len(self.signature)<=104
        m=struct.pack('<4I',self.command,len(self.client),len(self.auth),len(self.signature))
        m+=self.client.ljust(160,b'\0')+self.auth.ljust(40,b'\0')+self.signature.ljust(104,b'\0')
        assert len(m)==320
        return struct.pack('<4I',self.now,self.prior,self.flags,self.trial)+self.trusted.ljust(320,b'\0')+m

def trust(key,statement):
    from urllib.parse import urlsplit
    m=statement
    addr=urlsplit(m['origin'])
    assert m['origin']==f'http://localhost:{addr.port}'
    return b''.join([key,raw(m['account']),raw(m['refusal']),raw(m['subject']),raw(m['tip']),
       unb(m['credential']),unb(m['nonce']),unb(m['owner']),unb(m['instance']),
       word(m['issued']),word(addr.port),word(m['slot'])])

def run(d,case):
    # The simulation has only a fixed-size binary input and numeric outcome.
    p=sp.run([str(Path(d).resolve()/'obj/Vlocal_review')],cwd=d,input=case.pack(),
             capture_output=True,timeout=60)
    if p.returncode:raise RuntimeError('Digital simulator stopped, status '+str(p.returncode))
    r=list(map(int,p.stdout.split()))
    if len(r)!=7:raise RuntimeError('unexpected hardware output')
    return r
