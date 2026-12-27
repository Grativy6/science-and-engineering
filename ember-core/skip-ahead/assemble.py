"""Link a new final phase to the unmodified prefix of First Light in scratch space."""
from pathlib import Path
import hashlib
import json
import sys
import shutil

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"first-light"
sys.path.insert(0,str(PREV))
from build import need,build,run,main,EARLIER
from measure import HOT,cases

def prefix():
    source=(PREV/"walk.sv").read_bytes().replace(b"\r\n",b"\n")
    need(hashlib.sha256(source).hexdigest()=="3a77772910b682d30353dd75e494f05146e5e04747c3aa434a1c91bfd1ecffbd","recheck changed predecessor")
    text=source.decode("utf8")
    def between(a,b,replacement=""):
        nonlocal text
        i=text.index(a)
        j=text.index(b,i)
        text=text[:i]+replacement+text[j:]
    between("BOX_MASK=12","    integer kind","BOX_MASK=12;\n")
    text=text.replace("ph,period_value,j,base,finish;","ph,period_value;")
    between("    integer z[","    function automatic integer least_period")
    between("    function automatic integer bill","    // Successor")
    between("    integer spare_count","    wire narrow","""    integer spare_count,first;
    reg reach_l,reach_h,anchor_ok,spare_ok;
    reg [111:0] anchor_rows;
""")
    text=text.replace("    assign finished=phase==DONE;","""    wire tail_emit;
    wake_block_t tail_item;
    skip #(.BITS(BITS)) tail(
        .clk(clk),.reset_n(reset_n),.run(phase==BOX_MASK),
        .emit(tail_emit),.item(tail_item),.finished(finished),
        .testing(),.checking(),.quick(),.width(),.caps(),.phase_number());""")
    between("        // The crate generator","    end\n\n    always @* begin")
    between("          CHECK_C,CHECK_BILL:","          default:emit=0;",
            "          BOX_MASK:begin emit=tail_emit; item=tail_item; end\n")
    between("    integer i;\n    always @(posedge","    always @(posedge")
    between("            j<=1;base<=0;","        end else case(phase)","            a<=0;b<=0;\n")
    between("          BOX_MASK:begin\n","        endcase\n    end\nendmodule",
            "          BOX_MASK:phase<=BOX_MASK;\n          default:phase<=IDLE;\n")
    need("NEXT_GRID" not in text and "grid_rows" not in text,"retired loop still present")
    return text


def sources(folder,online):
    folder.mkdir()
    (folder/"walk.sv").write_text(prefix(),encoding="utf8")
    names=[PREV/"format.svh",PREV/"envelopes.sv",HERE/"skip.sv"]
    if online:names+=[PREV/v for v in HOT+["resolve.sv","top.sv"]]
    for src in names:shutil.copyfile(src,folder/src.name)
    return [folder/v.name for v in names]+[folder/"walk.sv"]


def compiled(tmp,bits,top,driver):
    files=sources(tmp/"source",top=="first_light")
    if top=="inspect":files.append(PREV/"inspect.sv")
    return build(tmp,bits,top,[str(f) for f in files+([PREV/v for v in EARLIER] if driver!="interruption.cpp" else [])+[PREV/driver]])


if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Pass a fresh output folder for standalone RTL")
    for src in sources(Path(sys.argv[1]).resolve(),True):print(src.name)
