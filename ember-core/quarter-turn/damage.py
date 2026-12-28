"""Single-bit injection at the read-only port, with clean controls before and after."""
from quarter import *


def test(tmp,bits,rate):
    tmp.mkdir()
    src=tmp/"src"
    files=sources(bits,src,rate)
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","    input wire [95:0] damage, output wire syndrome, match_here,")
    s=change(s,".route(route),",".route(route),.damage(damage),.syndrome(syndrome),")
    top.write_text(s,encoding="utf8")
    header=src/"prefix.sv"
    s=change(read(header),"    input wire [3:0] route,","    input wire [95:0] damage, output wire syndrome, input wire [3:0] route,")
    s=change(s,"line<=book[route];","line<=book[route]^damage;")
    s=change(s,"    wire live=phase", "    assign syndrome=parity_error;\n    wire live=phase")
    header.write_text(s,encoding="utf8")
    unit=old.build(tmp,bits,"first_light",list(map(str,files+[HERE/"damage.cpp"])),("-CFLAGS",f"-DEVENTS={rate}"))
    ready=timebook(bits,rate)["ready"]
    arg=str(ready)+" "+" ".join(str(v["live"]) for v in scans[bits-32]["paths"])+"\n"
    d=json.loads(old.run(tmp,unit,data=arg))
    need(d["clean"]==32 and d["rejected"]==1536,"coverage")
    d["rate"]=int(rate)
    print("PASS",d,flush=True)
    return d


if __name__=="__main__":
    scans=json.loads(Path(sys.argv.pop(1)).read_bytes())
    run_all(test)
