"""A host-side example. No receipt store, clock or digest engine is added to the tile."""
from hashlib import sha256
from struct import Struct
from issue import checked
HEADER=Struct('>4s16sQH')
EVENT=Struct('>BBBBBB')
def enroll(names):
    ids=[checked(s) for s in names]
    if len(set(ids))!=len(ids):raise ValueError('duplicate enrollment')
    return set(ids)
def pack(serial,first,rows):
    if not 1<=len(rows)<=65535 or not 0<=first<=2**64-len(rows):raise ValueError('invalid range')
    return HEADER.pack(b'TN01',checked(serial),first,len(rows))+b''.join(EVENT.pack(*r) for r in rows)
def read(blob):
    if len(blob)<HEADER.size:raise ValueError('short batch')
    magic,uid,first,n=HEADER.unpack_from(blob)
    if magic!=b'TN01' or not n or len(blob)!=HEADER.size+EVENT.size*n or first+n>2**64:raise ValueError('bad header')
    checked(uid.hex())
    return uid,first,list(EVENT.iter_unpack(blob[HEADER.size:]))
def accept(blob,expected_digest,cursors):
    # Both the digest and committed next positions must come from trusted storage.
    if sha256(blob).hexdigest()!=expected_digest:raise ValueError('content does not match')
    uid,first,rows=read(blob)
    if cursors.get(uid)!=first:raise ValueError('unknown or unexpected range')
    cursors[uid]=first+len(rows)
    return [(uid.hex(),first+i,row) for i,row in enumerate(rows)]
