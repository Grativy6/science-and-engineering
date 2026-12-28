"""Instrument the existing compute engine and connect the isolated reader."""
import tempfile,sys,os,re,json,hashlib,shutil,subprocess as sp
from pathlib import Path
from bank_source import HERE,ROOT,ORIGINAL,instrument,change,execute,sha,need,save
from writer_results import emit_rtl
ADDITIONS=[HERE/p for p in ("bank_verify.sv","bank_joint.sv","bank_guard.sv")]
CARD=(1,2,3,4,5,6,7,8,9,10,11,12,0)
def rom():
    # These sparse matrices implement a finite shift, not language.
    # Row i takes the previous row i-1. The second layer copies current
    # rows. One row lights one token score. All unused words are zero.
    words={}
    def term(addr,lane,value):
        old=words.get(addr,0)
        need(not (old>>(32*lane)) & 0xffffffff,"overlap")
        words[addr]=old|(value<<(32*lane))
    one=0x3f800000
    for i,token in enumerate(CARD):
        first=i*1422;second=1284*1422+i*2494
        for b in (first+136,second+1284):
            term(b,0,one);term(b,1,one|0x80000000);term(b,3,one)
        term(first+(0 if i==0 else 137+i-1),2,one)
        term(second+i,2,one)
        term(1284*1422+1208*2494+(token//4)*1209+i,token%4,one)
    need(len(words)==65,"sparse test")
    return """module diagnostic_rom(input wire [22:0] addr,output reg [127:0] value);
    always @* case(addr)
"""+"".join(f"        23'd{addr}:value=128'h{val:032x};\n" for addr,val in sorted(words.items()))+"""        default:value=0;
    endcase
endmodule
"""
def checked(s):
    s=instrument(s)
    old="""state_store mem(clk,write_pair,bank,read_bank,job,
        fault==4?12'd1284:fault==10?12'd1:
        (stage==DOT && read_idx<2492)?read_idx:12'd0,hidden_out,cell_out,hread,cread,fault);"""
    new="""wire [11:0] used_row,ordinary=(stage==DOT && read_idx<2492)?read_idx:12'd0;
    wire used_bank,cell_bank,checking,trip;
    state_store mem(clk,write_pair,cell_bank,used_bank^(checking && fault==14),job,
        fault==4?12'd1284:fault==10?12'd1:used_row,hidden_out,cell_out,hread,cread,fault);"""
    s=change(s,old,new)
    s=change(s,"reg [31:0] fc,ig,cell_v,tanh_c;","""reg [31:0] fc,ig,cell_v,tanh_c;
    bank_verify verify(clk,reset_n,write_pair,stage==IDLE,bank,job,ordinary,
        read_bank,hread,cread,res[0],cell_v,used_row,used_bank,cell_bank,checking,trip);""")
    s=change(s,"HID:if(k==0)begin x=gate[3];y=tanh_c;end",
              """HID:if(k==0)begin x=gate[3];y=tanh_c;end
              IDLE:if(k==0 && checking)begin x=gate[3];y=tanh_c;end""")
    s=change(s,"assign hidden_out=res[0];","assign hidden_out=(stage==IDLE && checking)?32'd0:res[0];")
    return s
def prepare(d):
    emit_rtl(d/"port")
    for p in ORIGINAL+ADDITIONS:
        body=p.read_text(encoding="utf8")
        if p==ORIGINAL[-1]:body=checked(body)
        (d/p.name).write_bytes(body.encode())
    (d/"diag.sv").write_bytes(rom().encode())
    return [p.name for p in ORIGINAL+ADDITIONS]+["diag.sv"]+sorted("port/"+p.name for p in (d/"port").glob("*.sv"))
def create(d,run):
    files=prepare(d)
    cmd=["verilator_bin","--cc","--savable","-Wno-WIDTH","-Wno-fatal","--top-module","bank_joint",
         "--exe","joint.cpp","-CFLAGS","-O2 -std=c++17",*files]
    log=execute(d,*cmd)
    need(not any(x in log for x in ("UNOPTFLAT","MULTIDRIVEN","LATCH")),log[-900:])
    if not run:
        print(log[-450:]);return
    header=(d/"obj_dir/Vbank_joint___024root.h").read_text()
    suffix=re.findall(r"\b(\w+__DOT__mem__DOT__hidden)\b",header)
    need(len(suffix)==1,suffix)
    (d/"joint.cpp").write_text((HERE/"bank_joint.cpp").read_text().replace("MEM_HIDDEN",suffix[0]))
    execute(d,"make","-j1","-C","obj_dir","-f","Vbank_joint.mk","OPT_FAST=-O2","Vbank_joint",timeout=125)
    return dict(inputs={f:sha(d/f) for f in [*files,"joint.cpp"]},cmd=cmd,version=execute(d,"verilator_bin","--version").strip())
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pair-check-") as wd:create(Path(wd),False)
