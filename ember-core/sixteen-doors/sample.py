"""Test actual aligned profiles just on either side of a sixteen-tick cut."""
from doors import HERE,sources,old,read,change,need,both,Path,sys,json


def test(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    files=sources(bits,src)+[old.PREV/f for f in old.EARLIER]
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","    input wire [12:0] test_stop, output wire hit_probe,match_here,")
    s=change(s,"    wire awake=reset_n","    assign hit_probe=decoder.hit_phase;\n    wire awake=reset_n")
    s=change(s,".start(start),.bound(binding)",".start(start),.test_stop(test_stop),.bound(binding)")
    top.write_text(s,encoding="utf8")
    path=src/"resolve.sv"
    s=change(read(path),"    input wire clk,reset_n,start,bound,stop,","    input wire [12:0] test_stop, input wire clk,reset_n,start,bound,stop,")
    last=728 if bits==32 else 785
    path.write_text(change(s,f"phase_index=={last}","phase_index==test_stop"),encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[HERE/"sample.cpp"])))
    sp=spares[bits-32]
    tests=[(sp["start"],sp["peak"])]
    for v in scans[bits-32]["packets"]:
        if v["tag"]!=12 and v["deepest"]>580:
            tests.append((v["id"],v["deepest"]))
    data="".join(f"{key} {d}\n" for key,d in tests)
    results=json.loads(old.run(tmp,unit,data=data))
    need(len(results)==6+3*len(tests),"coverage")
    need([r["armed"] for r in results[:6]]==[1,1,1,0,1,1],"one extra tick")
    print("PASS",bits,[(v["id"],v["hit"]) for v in results if v["budget"]==(729 if bits==32 else 786)],flush=True)
    return results


if __name__=="__main__":
    scans,spares=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(2)]
    both(test)
