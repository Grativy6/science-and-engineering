"""Validate measured schedules and embed the local timing bench."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
NOW=HERE
OLD=HERE.parent/"pocket-guide"


def read(name,base=NOW):
    return json.loads((base/"results.json").read_bytes())[name]


def need(ok,msg):
    if not ok:raise ValueError(msg)


def pack(v):
    return {k:v[k] for k in ("private_steps","private_rises","private_falls","capture","ready","reply")}


def data():
    result=[]
    digits=read("digits")
    need(digits==dict(first=512,pairs=131584,steps=17),"integer coverage")
    for i,bits in enumerate((32,33)):
        lo=i*2
        new,old,mapped,fault,ctrl=[read(k)[lo:lo+2] for k in
                                   ("timing","contrast","structure","damage","control")]
        floor=read("bounds")[i]
        prior=read("timing",OLD)[i]["trials"]
        order=read("ordered")[i]
        need(order==read("order",OLD)[i],"same addresses")
        need(new[0]["samples"]==new[1]["samples"]==old[0]["samples"]==old[1]["samples"],"different samples")
        for v,a in zip(new[0]["samples"],prior):
            need((v[0],v[1],v[2],v[4])==(a["id"],a["route"],a["match"],a["result"]),"old request")
        need(len(new[0]["samples"])==len(prior)+48,"route count")
        for dual,(ref,n,y,f,v) in enumerate(zip(old,new,mapped,fault,ctrl,strict=True)):
            need(all(r["bits"]==bits and r["dual"]==dual for r in (ref,n,y,f,v)),"build")
            need(ref["private_steps"]==n["private_steps"]+16,"divider")
            need(n["private_steps"]==prior[0]["armed"]-17,"previous steps")
            need(v["comparisons"]==n["private_steps"]*48 and v["written"]==1 and
                 v["stale_blocked"] and v["last_veto"] and v["cuts"]*3==v["withdrawals"],"handoff")
            for row in (ref,n):
                work=row["private_steps"]
                need(work==row["private_rises"]+row["private_falls"] and
                     row["private_falls"]==(work//2 if dual else 0),"step count")
                need(row["private_rises"]+1==row["capture"]==row["ready"]-1==row["reply"]-10,"status")
                need(row["accepted"]+row["denied"]==row["loads"] and row["answers"]==len(row["samples"]),"reads")
            need(f["rejected"]==1536 and f["wrong_releases"]==0 and f["clean"]==32,"ROM faults")
            need(y["bytes"]==192 and y["rom"]==dict(SIZE=16,WIDTH=96,RD_PORTS=1,WR_PORTS=0)
                 and y["lanes"]==1 and y["reg_total"]==y["reg_rise"]+y["reg_fall"],"storage")
        need(new[0]["reply"]>1024>new[1]["reply"] and floor["ideal_floor"]>1023,"limit")
        result.append(dict(bits=bits,new=list(map(pack,new)),old=list(map(pack,old)),floor=floor,
                           registers=[y["reg_total"] for y in mapped],samples=ctrl[1]["comparisons"],
                           cases=new[1]["loads"],guide=mapped[1]["bytes"],example=prior[0]["id"]))
    return result


if __name__=="__main__":
    payload=json.dumps(data(),separators=(",",":"))
    template=(HERE/"player.html.in").read_text(encoding="utf8")
    need(template.count("@DATA@")==1,"binding")
    out=template.replace("@DATA@",payload)
    target=HERE/"Both-Edges.html"
    if sys.argv[1:]==["--write"]:
        with target.open("x",encoding="utf8",newline="\n") as f:f.write(out)
    else:need(target.read_text(encoding="utf8")==out,"viewer out of date")
    print("PASS all four timing comparisons, slot counts, controls, guide, owner order, storage and bounds")
