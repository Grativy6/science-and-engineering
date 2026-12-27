"""Test the longest group, sparse phases, corrupted loads and reserved positions."""
from linker import sources,HERE,PREV,EARLIER,build,run,need,json,main

def test(tmp,bits):
    tmp.mkdir()
    files=sources(tmp/"src",True,8)+[PREV/p for p in EARLIER]+[HERE/"reserved.cpp"]
    unit=build(tmp,bits,"first_light",list(map(str,files)))
    out=json.loads(run(tmp,unit))
    trials=out["trials"]
    need(len({v["match"] for v in trials[:3]})==1,"group timing")
    need(len({v["decision"]-v["live"] for v in trials})==1,"failure deadline")
    print("PASS",bits,out["past_end"]-out["first"],len(trials),"boundary trials",flush=True)
    return out

if __name__=="__main__":main(test)
