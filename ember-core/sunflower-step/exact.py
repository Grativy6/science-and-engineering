"""Optional packing experiment on top of the four-step general tail."""
from sun import HERE, BASE, prior, need, old, read, change, sys, Path, REPLAY, json, tempfile
import sun
import importlib.util


def load_test(name):
    # Each lab has its own drivers with similar names. Import this exact file.
    spec=importlib.util.spec_from_file_location("sun_"+name,HERE/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def header(s):
    # Reduce padding using the actual height instead of a power of two.
    start=s.index("        log_h=0;")
    end=s.index("        trim=",start)
    s=s[:start]+"""        band_end=smaller(smaller(255,bound),w+7424/(limit>0?limit:1)-1);
"""+s[end:]
    s=change(s,"bound,log_h,band_end","bound,band_end")
    s=change(s,"weight,height_bit","weight")
    s=change(s,"item.last=log_h[3:0];","item.rows[61:53]=limit[8:0];")
    s=change(s,"13'((band_end-w+1)<<log_h)","13'((band_end-w+1)*limit)")
    # Every general aligned position occupies the same space, including holes.
    a=s.index("    integer lane,j,first")
    b=s.index("    always @* begin",a)
    s=s[:a]+"""    integer run_length;
    reg complete;
"""+s[b:]
    s=change(s,"        first=0;n=0;smallest=0;largest=0;","        run_length=0;")
    a=s.index("                item.kind=10;")
    b=s.index("            if(state==SPARE)",a)
    s=s[:a]+"""                run_length=smaller((254+q)/q-t+1,7424/(L>0?L:1));
                item.kind=15;item.trays=t[7:0];item.x=L[8:0];
                item.rows[61:53]=L[8:0];
                item.rows[52:40]=13'(run_length*L);
                amount=members*L*run_length*256;
            end
"""+s[b:]
    a=s.index("          ALIGN:begin")
    b=s.index("          PERIOD:begin",a)
    s=s[:a]+"""          ALIGN:begin
              ph<=0;subtotal<=0;
              if((t+run_length-1)*q>=255)begin state<=MASK;mask<=mask+2;end
              else t<=t+run_length;
          end
"""+s[b:]
    s=change(s,"amount=0;chunk=0;complete=1;advance=0;","amount=0;complete=1;")
    # The compact reduced-period calculation is unreachable in this 33-bit build.
    a=s.index("    integer survivors,")
    b=s.index("    always @* begin",a)
    s=s[:a]+"    integer subtotal;\n"+s[b:]
    a=s.index("        // The interior values")
    b=s.index("        // For common mass",a)
    return s[:a]+s[b:]


def expansion(s):
    s=change(s,"packet.kind==12 ? packet.rows[52:40]","(packet.kind==12 || packet.kind==15) ? packet.rows[52:40]")
    a=s.index("    wire [12:0] f=index")
    b=s.index("    wire [9:0] original",a)
    s=s[:a]+"""    wire aligned=packet.kind==15;
    wire [12:0] h={4'b0,packet.rows[61:53]};
    wire [12:0] column=index/(h>0?h:13'd1);
    wire [12:0] f=index-column*h;
    wire [12:0] w={5'b0,packet.width}+column;
"""+s[b:]
    s=change(s,".tag(band?4'd11:packet.kind)",".tag(band?4'd11:aligned?4'd10:packet.kind)")
    s=change(s,".trays(packet.trays)",".trays(aligned?packet.trays+column[7:0]:packet.trays)")
    s=change(s,".phase_number(band?",".phase_number((band||aligned)?")
    s=change(s,"            !original[9]);","            (aligned || !original[9]));")
    return s


def sources(style,folder,online=True):
    need(style=="exact","extra build")
    paths=sun.sources("four",folder,online)
    for file,fn in (("prefix.sv",header),("phase.sv",expansion)):
        path=folder/file
        path.write_text(fn(read(path)),encoding="utf8")
    return paths


def compiled(tmp,style,top,driver):
    tmp.mkdir(exist_ok=True)
    folder=tmp/"source"
    files=sources(style,folder,top=="first_light")
    if top=="inspect":
        files.append(prior.pack.probe(folder))
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    if driver=="check.cpp":
        driver=folder/"verify.cpp"
        driver.write_text(change(read(prior.BASE/"verify.cpp"),"g<=14;","g<=15;"),encoding="utf8")
    else:
        driver=old.PREV/driver
    return old.build(tmp,33,top,list(map(str,files+[driver])))


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Pass a new output directory. Only for first_light BITS=33.")
    for p in sources("exact",Path(sys.argv[1]).resolve()):
        print(p.name)
