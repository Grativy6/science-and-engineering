"""Verify the diagonal and residue circuit against every original width subtotal."""
from doors import HERE,old,both,need,sys,json,sources

def check(tmp,bits):
    tmp.mkdir()
    units=[v for v in sources(bits,tmp/"src",False) if v.name in ("format.svh","prefix.sv")]
    units.extend(old.PREV/v for v in old.EARLIER)
    unit=old.build(tmp,bits,"halve",list(map(str,units+[HERE/"halve.sv",HERE/"halve.cpp"])))
    data=json.loads(old.run(tmp,unit))
    need(data["peak"]==723 and data["zero"]==266 and data["checks"]==(12579 if bits==32 else 12588),"coverage")
    print("PASS",data,flush=True)
    return data

if __name__=="__main__":
    both(check)
