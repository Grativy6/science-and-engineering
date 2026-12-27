"""Reproducible composition with the untouched Skip Ahead and First Light sources."""
from pathlib import Path
import json,shutil,sys
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"skip-ahead"
sys.path.insert(0,str(PRIOR))
from assemble import PREV,prefix,need,main,run,build,HOT,EARLIER,cases
# build.py and measure.py on the earlier paths have their own fixture names.
# Prefer this lab for everything else.
sys.path.insert(0,str(HERE))


def scanner():
    s=prefix()
    def cut(left,right,replacement=""):
        nonlocal s
        i=s.index(left);j=s.index(right,i)
        s=s[:i]+replacement+s[j:]
    cut("        WIDE_SET=7,","        BOX_MASK=12;","        TRAY_WINDOWS=7,\n")
    cut("    integer kind,","    function automatic integer least_period",
        "    integer kind,w,mask,p,y,t,ph,period_value;\n")
    cut("    // Successor","    integer mask_low")
    cut("    wire narrow=", "    wire tail_emit;","""    wire tray_emit,tray_done;
    wire [3:0] tray_section;
    wake_block_t tray_item;
    windows #(.BITS(BITS)) scan_trays(
        .clk(clk),.reset_n(reset_n),.run(phase==TRAY_WINDOWS),
        .emit(tray_emit),.item(tray_item),.finished(tray_done),.section(tray_section));
""")
    cut("          PROFILE,WAIT_PROFILE:", "          BOX_MASK:begin emit=",
        "          TRAY_WINDOWS:begin emit=tray_emit;item=tray_item;section=tray_section;end\n")
    cut("            phase<=IDLE;kind<=0;","        end else case(phase)","""            phase<=IDLE;kind<=0;w<=1;mask<=2;p<=1;
            y<=0;t<=1;ph<=0;period_value<=2;
""")
    cut("                      phase<=WIDE_SET;","                  end\n              end else if(least_period",
        "                      phase<=TRAY_WINDOWS;kind<=6;\n")
    cut("          WIDE_SET:begin","          BOX_MASK:phase<=BOX_MASK;","""          TRAY_WINDOWS:if(tray_done)begin phase<=BOX_MASK;kind<=8;end
""")
    need("envelopes" not in s and "WIDE_SET" not in s,"old geometry")
    return s


def selector():
    s=(PREV/"resolve.sv").read_text(encoding="utf8")
    old="    wire [32:0] limit=cursor+33'(item.slots)*33'(item.span);"
    need(s.count(old)==1,"cursor location")
    s=s.replace(old,"""    wire [12:0] repeats;
    bundle_count #(.BITS(BITS)) length(.item(item),.repeats(repeats));
    wire [32:0] limit=cursor+33'(item.slots)*33'(item.span)*33'(repeats);
    reg [32:0] family_index;
    wire [32:0] quotient_next;
    wire [10:0] local_slot;
    wake_block_t expanded;
    unpack_stage expand(.src(winner),.part(count[1:0]-2'd1),
        .ordinal(count==33?quot:family_index),.dst(expanded),
        .rest(quotient_next),.owner(local_slot));
""")
    s=s.replace("stage<=IDLE;original<=0;","stage<=IDLE;original<=0;family_index<=0;")
    i=s.index("              DIVIDE:begin")
    j=s.index("              SELECT:begin",i)
    return s[:i]+"""              DIVIDE:begin
                  count<=count+1'b1;
                  if(count<=32)begin
                      quot<={quot[31:0],accept};
                      rem<=reduced[8:0];
                      if(count==32 && BITS==32)stage<=SELECT;
                  end else begin
                      // Three constant ticks for the general format, on every key.
                      family_index<=quotient_next;winner<=expanded;
                      if(count==33)quot<={22'b0,local_slot};
                      if(count==35)begin
                          if(!expanded.possible)bad<=1;
                          stage<=SELECT;
                      end
                  end
              end
"""+s[j:]


def sources(folder,online=True):
    folder.mkdir()
    paths=[PREV/"format.svh",PRIOR/"skip.sv",HERE/"windows.sv",HERE/"bundle.sv"]
    if online:paths.extend([PREV/f for f in HOT]+[PREV/"top.sv"])
    for path in paths:shutil.copyfile(path,folder/path.name)
    files=[folder/path.name for path in paths]
    (folder/"walk.sv").write_text(scanner(),encoding="utf8")
    files.append(folder/"walk.sv")
    if online:
        (folder/"resolve.sv").write_text(selector(),encoding="utf8")
        files.append(folder/"resolve.sv")
    return files


def compiled(tmp,bits,top,driver):
    if not tmp.exists():tmp.mkdir()
    files=sources(tmp/"source",top=="first_light")
    if top=="inspect":files.append(HERE/"inspect.sv")
    if driver!="interruption.cpp":files.extend(PREV/v for v in EARLIER)
    files.append((HERE if driver=="check.cpp" else PREV)/driver)
    return build(tmp,bits,top,list(map(str,files)))


if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Pass a fresh output folder")
    for f in sources(Path(sys.argv[1]).resolve()):print(f.name)
