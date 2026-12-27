"""Stage the 32-bit one-lane reader in a new directory only."""
from pathlib import Path
import json,sys,tempfile

HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"the-short-list"
SUN=HERE.parent/"sunflower-step"
sys.path.insert(0,str(PREVIOUS))
import assemble_list as short
from assemble_list import read,change,need,old,REPLAY


def replace_part(s,start,end,value):
    a=s.index(start)
    return s[:a]+value+s[s.index(end,a):]


def front(s):
    s=replace_part(s,"    integer lane,j,first","    reg complete;",read(HERE/"align.inc")+"\n")
    s=replace_part(s,"        amount=0;chunk=0;","        if(state==SIMPLE)", "        amount=0;complete=1;\n")
    s=replace_part(s,"                item.kind=10;","            if(state==SPARE)", """                item.kind=10;item.trays=t[7:0];item.x=L[8:0];
                item.last=height_bits[3:0];
                item.rows[52:40]=13'(run_length<<height_bits);
                if(regular)begin
                    amount=members*L*run_length*(512-(2*t+run_length-2)*(q-p))/2;
                end else begin
                    complete=ph+1>=short_period;
                    amount=(subtotal+slot_sum)*scale*members;
                end
            end
""")
    s=replace_part(s,"          MASS:begin","          PERIOD:begin","""          MASS:begin
              if((next_mass-1)*q>=255)begin state<=ALIGN;t<=1;ph<=0;end
              else t<=next_mass;
          end
          ALIGN:begin
              if(!complete)begin ph<=ph+1;subtotal<=subtotal+slot_sum;end
              else begin
                  ph<=0;subtotal<=0;
                  if((t+run_length-1)*q>=255)begin state<=MASK;mask<=mask+2;end
                  else t<=t+run_length;
              end
          end
""")
    s=change(s,"survivors, step_period, scale","survivors, scale")
    return change(s,"        step_period=cycle_length(survivors);","")


def windows(s):
    s=replace_part(s,"// On the FAMILY edge","    integer lane,pack_k;",read(HERE/"axes.inc")+"\n")
    s=change(s,"state==FAMILY && eligible && x0<=x1 && y0<=y1 && weight_rows>0",
               "state==FAMILY && ready_axis && axis_weight>0")
    s=change(s,"            state<=FAMILY;narrow<=0;", """            total_offsets<=0;total_loss<=0;ready_axis<=0;
            state<=FAMILY;narrow<=0;""")
    s=change(s,"        else if(next_family)begin","""        else if(narrow && state==FAMILY && !ready_axis)begin
            total_offsets<=total_offsets+ways_x;
            total_loss<=total_loss+loss;
            if(sa[36])begin ready_axis<=1;a<=0;end
            else a<=sa[35:0];
        end else if(next_family)begin""")
    s=change(s,"if(!sb[36])b<=","if(!narrow && !sb[36])b<=")
    s=change(s,"                if(!narrow && (r+1)*d<=p+q-2)","""                total_offsets<=0;total_loss<=0;ready_axis<=0;
                if(!narrow && (r+1)*d<=p+q-2)""")
    return s


def crates(s):
    leap=read(SUN/"leap.inc").replace("PASSES=1","PASSES=4").replace("TIGHTEN=0","TIGHTEN=1")
    s=replace_part(s,"// Earliest next left","// In a single crate",leap+"""
    wire omit_mask=2*q+1-w>4*p && (w==6 || (w==5 && p<3));
    integer last_q,first_p,kg,bill_lo,bill_hi,band_a,band_z,floor_k,ship_cap;
    reg one_bill,two_limit;
""")
    # Move the declarations before the first combinational use.
    a=s.index("    wire omit_mask=")
    b=s.index("// In a single crate",a)
    declarations=s[a:b]
    s=s[:a]+s[b:]
    s=change(s,"    function automatic integer least_period",declarations+"    function automatic integer least_period")
    s=replace_part(s,"        single_crate=0;","        // Does a suffix",read(HERE/"invoice.inc"))
    need(s.count("f+phase_step")==4,"landing points")
    s=s.replace("f+phase_step","landing")
    s=change(s,"count<2 || omit_mask","count<2 || omit_mask || landing>=limit")
    return change(s,"else begin f<=0;state<=PREP;end","else begin f<=landing;state<=PREP;end")


def decode(s):
    s=change(s,"length=packet.kind==12 ?","length=(packet.kind==10 || packet.kind==12 || packet.kind==15) ?")
    s=change(s,"    wire band=packet.kind==12;","""    wire band=packet.kind==12;
    wire aligned=packet.kind==10;
    wire [12:0] column=index>>packet.last;
"""+read(HERE/"shape.inc"))
    s=change(s,".trays(packet.trays)",".trays(aligned ? packet.trays+column[7:0] : packet.trays)")
    s=change(s,".phase_number(band?",".phase_number((band||aligned)?")
    s=change(s,"            !original[9]);","            (aligned ? f<{4'd0,packet.x} : !original[9]));")
    s=change(s,"        result=phase_item;","        result=phase_item;vmax=0;hindex=0;candidate=0;")
    return replace_part(s,"        end else if(BITS==32 && packet.kind==15)begin",
                        "        end else if(packet.kind==14)begin",read(HERE/"narrow_leaf.inc"))


def sources(folder,online=True):
    files=short.sources(32,folder,online,1)
    for name,fn in (("prefix.sv",front),("windows.sv",windows),("phase.sv",decode),("skip.sv",crates)):
        p=folder/name
        p.write_text(fn(read(p)),encoding="utf8")
    return files


def compiled(tmp,top,driver):
    tmp.mkdir(exist_ok=True)
    folder=tmp/"source"
    files=sources(folder,top=="first_light")
    if top=="inspect":
        files.append(short.pack.probe(folder))
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    if driver=="check.cpp":
        driver=folder/"verify.cpp"
        driver.write_text(change(read(short.BASE/"verify.cpp"),"g<=14;","g<=15;"),encoding="utf8")
    else:
        driver=old.PREV/driver
    return old.build(tmp,32,top,list(map(str,files+[driver])))


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Pass a fresh export folder. Set first_light BITS=32.")
    for f in sources(Path(sys.argv[1]).resolve()):
        print(f.name)
