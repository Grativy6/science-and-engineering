"""Observe width selection only on a test build and check every band's endpoints."""
from guide import HERE,sources,old,need,change,read,both,sys,Path,json


def test(tmp,bits):
    tmp.mkdir()
    src=tmp/"source"
    paths=sources(bits,src)
    top=src/"top.sv"
    s=change(read(top),"    output wire match_here,","""    output wire running,searching,end_step,hit_probe,
    output wire [7:0] width_probe,left_probe,middle_probe,
    output wire [8:0] g_probe,
    output wire [32:0] mass_probe,offset_probe,
    output wire [12:0] local_probe,
    output wire match_here,""")
    s=change(s,"    wire awake=reset_n","""    assign running=scanner.head_active || scanner.tray_active || scanner.crate_active;
    assign searching=seek;
    assign end_step=seek_last;
    assign hit_probe=decoder.hit_phase;
    assign width_probe=decoder.first_w;
    assign left_probe=window.width;
    assign middle_probe=window.trays;
    assign g_probe=decoder.g;
    assign mass_probe=seek_value;
    assign offset_probe=decoder.quot;
    assign local_probe=decoder.within_row;
    wire awake=reset_n""")
    top.write_text(s,encoding="utf8")
    paths.extend(old.PREV/v for v in old.EARLIER)
    unit=old.build(tmp,bits,"first_light",list(map(str,paths+[HERE/"depth.cpp"])))
    d=deep[bits-32]
    out=json.loads(old.run(tmp,unit,data=f"{d['start']} {d['last']}\n"))
    need(out["resets"]==8 and out["loads"]==2*out["groups"]+10,"loads")
    print("PASS",bits,out["groups"],out["loads"],out["longest"][0]["found"],flush=True)
    return out


if __name__=="__main__":
    deep=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(test)
