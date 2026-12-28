"""Remove exactly one public tick in a temporary negative control."""
from guide import HERE,lane,old,need,read,change,sources,both,sys,json,Path


def test(tmp,bits):
    tmp.mkdir()
    folder=tmp/"test"
    paths=sources(bits,folder)
    header=folder/"prefix.sv"
    n=1262 if bits==32 else 1113
    altered=change(read(header),f"integer EDGES={n};",f"integer EDGES={n-1};")
    header.write_text(altered,encoding="utf8")
    top=folder/"top.sv"
    s=change(read(top),"    output wire match_here,","    output wire drain_probe,count_probe,match_here,")
    s=change(s,"    wire awake=reset_n","""    assign drain_probe=private_done;
    assign count_probe=decoder.cursor==decoder.expected_end;
    wire awake=reset_n""")
    top.write_text(s,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,paths+[lane.HERE/"early.cpp"])))
    r=scans[bits-32]
    ready=r["walk_done"]+(729 if bits==32 else 786)+(43 if bits==32 else 46)
    slow=next(v for v in r["paths"] if v["active"]==n)
    index=slow["runs"].index(max(slow["runs"]))
    book=json.loads(read(HERE/"image.json"))[bits-32]
    key=slow["first"]+(book[slow["path"]][index-1][0] if index else 0)
    raw=old.run(tmp,unit,data=f"{r['paths'][0]['live']} {key} {ready}\n")
    result=json.loads(raw)
    result["id"]=key
    print("PASS",result,flush=True)
    return result


if __name__=="__main__":
    scans=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(test)
