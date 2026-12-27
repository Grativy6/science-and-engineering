"""Compile the closed two-lab domain. No private record is part of the shared tables."""
import bisect
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from compact import (EMPTY,HOLD,WORDS,MOVES,require,positions,histories,compile_profile,
                     normalized,rows,record,encode_body,pack,MODES,decode_body)

WORDS7=struct.Struct("<7H")


def collect():
    templates={}
    counts=Counter()
    for family,index,s in histories():
        candidates=positions(s)
        p=compile_profile(candidates)
        norm,base,width=normalized(p)
        pool=templates.setdefault(norm,set())
        for n,k in candidates:pool.add((n-base,k))
        counts["sources"]+=1
        counts["source_records"]+=len(candidates)
    require(counts["sources"]==115010 and counts["source_records"]==2105921,"source sweep")
    return templates,counts


def curve(norm):
    """Entire public observation string, in order of increasing possible minimum."""
    active=rows(norm)
    span=256-max(h for k,l,h in active)
    bases=tuple({n*7+k-1 for k,l,h in active for n in (l,h)})
    stream=bytearray()
    for j in range(span):
        offset=j*7
        out=list(WORDS[offset+bases[0]])
        for b in bases[1:]:
            other=WORDS[offset+b]
            for q in range(7):
                if out[q]!=other[q]:out[q]=65535
        if not norm[1]:out[3]=65535
        stream.extend(WORDS7.pack(*out))
    return bytes(stream)


def normalized_bytes(norm):
    return (record(norm,0,0)&((1<<113)-1)).to_bytes(15,"little")


class Catalog:
    def __init__(self,templates):
        # Complete bytes, not a digest, define equality. The first template
        # covering each actual slot acts as its arithmetic representative.
        equiv={}
        shapes=bytearray()
        self.class_for={}
        self.body={}
        modes=Counter()
        normalized_positions=0
        raw_slots=0
        for i,(norm,slots) in enumerate(templates.items()):
            key=curve(norm)
            info=equiv.setdefault(key,(len(equiv),{}))
            self.class_for[norm]=info[0]
            body=encode_body(norm)
            self.body[norm]=body
            mode,width,active,uniform=decode_body(body)
            modes[MODES[mode]]+=1
            span=len(key)//14
            require(width+span==256,"width mismatch")
            for slot in slots:info[1].setdefault(slot,i)
            shapes.extend(normalized_bytes(norm))
            raw_slots+=span*len(slots)
            normalized_positions+=span
        headers=bytearray()
        members=bytearray()
        self.entries=[]
        self.starts=[]
        offset=1
        for obs,(j,mapping) in equiv.items():
            span=len(obs)//14
            index=len(members)//4
            require(0<span<256 and index<1<<18 and j==len(self.starts),"header")
            headers.extend((offset|(span<<24)|(index<<32)).to_bytes(7,"little"))
            self.starts.append(offset)
            slots={}
            for order,slot in enumerate(sorted(mapping)):
                rel,k=slot
                shape=mapping[slot]
                require(0<=rel<=256-span and 1<=k<=7 and shape<1<<15,"member")
                members.extend((rel|(k<<8)|(shape<<11)).to_bytes(4,"little"))
                slots[slot]=order
            self.entries.append((span,slots))
            offset+=span*len(mapping)
        self.curves=tuple(equiv)
        self.size=offset-1
        require(self.size<1<<24 and len(self.starts)<1<<14,"catalog width")
        self.rom=tuple(bytes(b) for b in (headers,members,shapes))
        self.meta=dict(templates=len(templates),translated_templates=normalized_positions,
            original_slots_after_moves=raw_slots,classes=len(equiv),slots=len(members)//4,
            states=self.size,bits=self.size.bit_length(),direct_modes=dict(modes),
            rom_bytes=list(map(len,self.rom)),total_bytes=sum(map(len,self.rom)),
            hashes=[sha256(b).hexdigest() for b in self.rom])

    def encode(self,p,n,k):
        norm,base,_=normalized(p)
        j=self.class_for.get(norm)
        require(j is not None,"unlisted shape: use the direct codec")
        span,slots=self.entries[j]
        require((n-base,k) in slots,"slot is outside catalog")
        return self.starts[j]+span*slots[n-base,k]+base

    def restore(self,code):
        require(type(code)==int and 1<=code<=self.size,"invalid ID")
        directory,slots,rows=self.rom
        j=bisect.bisect_right(self.starts,code)-1
        head=int.from_bytes(directory[j*7:j*7+7],"little")
        span=(head>>24)&255
        order,base=divmod(code-(head&0xffffff),span)
        addr=4*((head>>32)+order)
        slot=int.from_bytes(slots[addr:addr+4],"little")
        addr=15*(slot>>11)
        endpoints=rows[addr:addr+15]
        full=tuple((l+base,h+base) if (l,h)!=EMPTY else EMPTY
                   for l,h in zip(endpoints[:14:2],endpoints[1:14:2]))
        return (full,bool(endpoints[14]&1)),(slot&255)+base,(slot>>8)&7

    def write(self,root):
        for name,data in zip(("headers.bin","members.bin","shapes.bin"),self.rom):
            with (root/name).open("xb") as f:f.write(data)
        with (root/"layout.json").open("x",encoding="utf8") as f:json.dump(self.meta,f,indent=2)


if __name__=="__main__":
    c=Catalog(collect()[0])
    if len(sys.argv)==2:
        p=Path(sys.argv[1]);p.mkdir();c.write(p)
    print(json.dumps(c.meta,indent=2))
