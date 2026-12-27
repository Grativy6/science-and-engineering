"""Measure an entire power-up from the raw, retained word."""
from build import HERE,SCAN,EARLIER,need,run,build,main,json
HOT=["../three-bits-home/tray.sv","../lending-library/recipes.sv","../tomorrows-peaches/neighbor.sv","../no-catalog/gate.sv"]
DUT=SCAN+HOT+["resolve.sv","top.sv"]

def cases(bits):
    original=json.loads((HERE.parent/"no-catalog"/"cases.json").read_bytes())
    # Both formats can represent this additional periodic case. The old
    # player's Extra bit example exercises this mode on the general gate only.
    extra=("Periodic spare",588834479 if bits==32 else 825343840)
    return [(v["name"],v[str(bits)]) for v in original if str(bits) in v]+[extra]

def replay(tmp,bits):
    unit=build(tmp,bits,"first_light",DUT+EARLIER+["wake.cpp"])
    tests=cases(bits)
    result=[]
    for name,key in tests:
        raw=run(tmp,unit,data=str(key)+"\n")
        trial=json.loads(raw)
        need(trial["id"]==key,"key")
        trial["case"]=name
        result.append(trial)
        print("PASS",bits,name,trial["match"],trial["armed"],trial["reply"],flush=True)
    for field in ("scan","decoded","armed","request","reply"):
        need(len({v[field] for v in result})==1,field)
    need({v["mode"] for v in result}==set(range(9)),"coverage")
    for v in result:
        need(v["decoded"]==v["scan"]+42 and v["armed"]==v["decoded"]+1
             and v["request"]==v["armed"]+1 and v["reply"]==v["request"]+8,"timing")
    return dict(bits=bits,trials=result)

if __name__=="__main__":main(replay)
