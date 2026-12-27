"""Use one clocked phase lane. The new format constants are generated offline."""
from pathlib import Path
import json,sys,tempfile
from address8 import layout
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"four-paths"
sys.path.insert(0,str(BASE))
import paths as prior
from paths import lane,old,read,change,need,both

REPLAY=1368
EDGES={32:6738,33:6489}


def front(s):
    s=s[:s.index("module walk #")]
    s=change(s,"clk,reset_n,run,late_spare,seek,","clk,reset_n,run,seek, input wire [1:0] spare_part,")
    s=change(s,"state<=late_spare?PERIOD:SIMPLE;","state<=spare_part==0?SIMPLE:PERIOD;")
    s=change(s,"m<=late_spare?2:1;period<=late_spare?4:2;", """m<=spare_part<2?1:spare_part==2?2:3;
            period<=spare_part==0?2:spare_part==3?63:4;""")
    s=change(s,"period>max_per && (late_spare ? m==6 : m==1);","""(
        (spare_part==0 && m==1 && period>=4) ||
        (spare_part==1 && m==1 && period>max_per) ||
        (spare_part==2 && m==3 && period>60) ||
        (spare_part==3 && m==6 && period>max_per));""")
    s=change(s,"        if(trim && w<=6)band_end=smaller(6,band_end);","""        // Keep tall columns off the expensive side of a binary split.
        if(limit>230)band_end=smaller(w+15,band_end);
        else if(limit>200)band_end=smaller(w+31,band_end);
        if(trim && w<=6)band_end=smaller(6,band_end);""")
    s=change(s,"2304","1368")
    s=change(s,"reg [13:0] left;","reg [12:0] left;")
    s=change(s,"left<=14'(EDGES)","left<=13'(EDGES)")
    return s+read(HERE/"walk.sv")+"\n"


def tray(s):
    s=change(s,"    input wire clk,reset_n,run,","    input wire clk,reset_n,run,last_trays,")
    s=change(s,"narrow<=0;p<=1;q<=2;r<=0;w<=1;","""narrow<=0;
            p<=last_trays?(BITS==32?5:6):1;q<=last_trays?7:2;r<=0;w<=1;""")
    s=change(s,"else if(p==6 && q==7)state<=DONE;","""else if(last_trays ? (p==6 && q==7) :
                    (p==5 && q==(BITS==32?6:7)))state<=DONE;""")
    # Among the ranks with first height 1 only the first W can be legal.
    return change(s,"13'(36<<w)","13'(36*(w+(1<<(w-1))))")


def recover(s):
    return change(s,"left_rank={19'd0,index}/36;depth=0;previous=0;","""left_rank={19'd0,index}/36;
        // Restore original subset rank before the usual private unrank.
        if(packet.width>=1 && packet.width<=6 && left_rank>{24'd0,packet.width})
            left_rank=left_rank+(1<<({24'd0,packet.width}-1))-{24'd0,packet.width};
        depth=0;previous=0;""")


def crate(s):
    s=change(s,"input wire clk,reset_n,run,late_crate,","input wire clk,reset_n,run, input wire [1:0] crate_part,")
    s=change(s,"w<=late_crate?((BITS==32)?3:4):1;mask<=2;", """w<=crate_part==3?(BITS==32?4:5):
                crate_part==2?(BITS==32?3:4):1;
            mask<=crate_part==3?(BITS==32?244:240):2;""")
    return change(s,"""if(mask>254)begin
                  if(w==(late_crate?6:((BITS==32)?2:3)))state<=DONE;""","""if(crate_part==2 && w==(BITS==32?4:5) && mask>=(BITS==32?244:240))
                  state<=DONE;
              else if(mask>254)begin
                  if(w==(crate_part>=2?6:((BITS==32)?2:3)))state<=DONE;""")


def top(s,bits):
    boundaries=layout()[bits-32]
    s=s[:s.index("    localparam [32:0] A=")]+(
        "    localparam [32:0] "+",".join(f"{name}=33'd{value}" for name,value in zip("ABCDEFG",boundaries))+";\n"
        )+s[s.index("    localparam [32:0] END_ADDR="):]
    # Balance by public work, not by a count of raw addresses.
    s=s[:s.index("    wire [1:0] route=")]+"""    wire [2:0] route=value<D?
        (value<B?(value<A?3'd0:3'd1):(value<C?3'd2:3'd3)):
        (value<F?(value<E?3'd4:3'd5):(value<G?3'd6:3'd7));
    wire [32:0] entry=value<D?
        (value<B?(value<A?33'd1:A):(value<C?B:C)):
        (value<F?(value<E?D:E):(value<G?F:G));
    wire [32:0] limit=value<D?
        (value<B?(value<A?A:B):(value<C?C:D)):
        (value<F?(value<E?E:F):(value<G?G:END_ADDR));
"""+s[s.index("    // Keep fine-grained"):]
    return s


def sources(bits,folder,online=True):
    files=prior.sources(bits,folder,online)
    edits={"prefix.sv":front,"windows.sv":tray,"phase.sv":recover,"skip.sv":crate}
    if online:
        edits.update({"top.sv":lambda s:top(s,bits),
                      "resolve.sv":lambda s:change(s,"phase_index==2303","phase_index==1367").replace("same 2304","same 1368")})
    for name,fn in edits.items():
        path=folder/name
        path.write_text(fn(read(path)),encoding="utf8")
    return files


def build(tmp,bits,driver):
    tmp.mkdir(exist_ok=True)
    files=sources(bits,tmp/"source")
    if driver!="interruption.cpp":
        files.extend(old.PREV/f for f in old.EARLIER)
    return old.build(tmp,bits,"first_light",list(map(str,files+[old.PREV/driver])))


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh output directory. Set first_light BITS to match.")
    for f in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):
        print(f.name)
