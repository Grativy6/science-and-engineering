"""Remove exactly one public tick in a temporary negative control."""
from lane import HERE,old,need,read,change,sources,both,sys,json,Path


def test(tmp,bits):
    tmp.mkdir()
    folder=tmp/"test"
    paths=sources(bits,folder)
    header=folder/"prefix.sv"
    altered=change(read(header),"(BITS==32)?25079:24341;","(BITS==32)?25078:24340;")
    header.write_text(altered,encoding="utf8")
    top=folder/"top.sv"
    s=change(read(top),"    output wire match_here,","    output wire drain_probe,count_probe,match_here,")
    s=change(s,"    wire awake=reset_n","""    assign drain_probe=private_done;
    assign count_probe=decoder.cursor==decoder.expected_end;
    wire awake=reset_n""")
    top.write_text(s,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,paths+[HERE/"early.cpp"])))
    r=scans[bits-32]
    ready=r["walk_done"]+7424+(43 if bits==32 else 46)
    raw=old.run(tmp,unit,data=f"{r['last_low']} {r['first_high']} {ready}\n")
    result=json.loads(raw)
    print("PASS",result,flush=True)
    return result


if __name__=="__main__":
    scans=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(test)
