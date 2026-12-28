"""Vary the saved interval behind a fixed route. Compare the entire outward trace."""
from guide import HERE,json,Path,sys,old,need,read,change,sources,both


def test(tmp,bits):
    tmp.mkdir()
    src=tmp/"src"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","""    output wire evaluating,jumping,match_here,
    output wire [1:0] which,output wire [3:0] row_probe,output wire """)
    s=change(s,"    wire awake=reset_n","""    assign evaluating=scanner.expand;
    assign jumping=scanner.live && scanner.skip_now;
    assign row_probe=scanner.chosen;
    assign which=scanner.step;
    wire awake=reset_n""")
    top.write_text(s,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[HERE/"inside.cpp"])))
    image=json.loads(read(HERE/"image.json"))[bits-32]
    paths=order[bits-32]["paths"]
    limits=[]
    for v,pair in zip(paths,image,strict=True):
        points=[v["first"],*(v["first"]+n for n,_ in pair),v["last"]+1]
        limits.extend(zip(points,points[1:]))
    out=json.loads(old.run(tmp,unit,data="".join(f"{a} {b}\n" for a,b in limits)))
    for v,r in zip(paths,out,strict=True):
        need([e["work"] for e in r["examples"]]==v["runs"],"lengths")
        need(v["path"]==r["route"] and r["public"]==0,"observation")
    print("PASS",bits,len(out)*3,"same door comparisons",flush=True)
    return out


if __name__=="__main__":
    order=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(test)
