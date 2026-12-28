"""Wire consumption checks into the existing private diagnostic writer."""
import sys,os,tempfile,re,subprocess as sp,json
from pathlib import Path
import bank_joint
from bank_source import HERE,ROOT as OLD,need,sha,execute,save,change
ROOT=OLD.parent/"use-01"
def augment(s,split=0):
    start=s.index("    state_store mem(clk,write_pair")
    end=s.index("    wire [31:0] vector=",start)
    original=s[start:end]
    need("fault==14" in original and "wire h_enabled=" in original,"store")
    body="""    wire h_enabled=time_index!=0 || fault==1;
    wire c_enabled=time_index!=0 || fault==2;
    wire mem_hbank,mem_cbank,watch,crossed;
    wire [11:0] mem_hrow,mem_crow;
    wire [12:0] watch_addr;
    wire h_use=reset_n && stage==DOT && (recurrent?h_enabled:job>=1284);
    wire c_use=reset_n && stage==FC && c_enabled;
    wire [11:0] physical_hrow=fault==4?12'd1284:fault==10?12'd1:used_row;
    pair_bus routing(h_use,c_use,checking,write_pair,used_bank^(checking && fault==14),
        cell_bank,physical_hrow,job,mem_hbank,mem_cbank,watch,crossed,
        mem_hrow,mem_crow,watch_addr);
    wire [12:0] mark_write_addr;
    state_store mem(clk,write_pair,mem_cbank,mem_hbank,mem_crow,
        mem_hrow,hidden_out,cell_out,hread,cread,fault,mark_write_addr);
    wire at_use;
    pair_store #(.SPLIT(SPLITTING)) evidence(clk,write_pair,mark_write_addr,watch_addr,
        hread,cread,hidden_out,cell_out,watch,crossed,at_use);
""".replace("SPLITTING",str(split))
    s=change(s,original,body)
    s=change(s,"output wire [31:0] qh,qc,input wire [3:0] fault","output wire [31:0] qh,qc,input wire [3:0] fault,output wire [12:0] mark_write_addr")
    return change(s,"wire [12:0] wr=(prior?0:2492)+unit_id;","wire [12:0] wr=(prior?0:2492)+unit_id;\n    assign mark_write_addr=wr;")
def prepare(d,split=0):
    files=bank_joint.prepare(d)
    p=d/"whole_ember.sv"
    p.write_text(augment(p.read_text(),split),encoding="utf8",newline="\n")
    s=(d/"bank_joint.sv").read_text()
    s=change(s,"module bank_joint(","""module bank_joint(
    output wire monitor,watch,other_half,input wire block_on_error,
    output wire [12:0] watch_addr,""")
    s=change(s,"assign trap=core_trap ||","""assign monitor=engine.at_use;
    assign watch_addr=engine.watch_addr;
    assign watch=engine.watch;
    assign other_half=engine.c_use;
    assign trap=(block_on_error && monitor) || core_trap ||""")
    s=change(s,".crow(job<2492?job:12'b0)",".crow(engine.mem.unit_id<2492?engine.mem.unit_id:12'b0)")
    (d/"bank_joint.sv").write_text(s,encoding="utf8",newline="\n")
    (d/"pair_bus.sv").write_bytes((HERE/"pair_bus.sv").read_bytes())
    return files+["pair_bus.sv"]
def main_source():
    base=(HERE/"bank_joint.cpp").read_text()
    return base[:base.index("static void run(")] + (HERE/"pair_trial.cpp").read_text()
def make(d,split):
    files=prepare(d,split)
    cmd=["verilator_bin","--cc","--savable","-Wno-WIDTH","-Wno-fatal","--top-module","bank_joint",
        "--exe","trial.cpp","-CFLAGS","-O2 -std=c++17",*files]
    log=execute(d,*cmd)
    need(not any(x in log for x in ("UNOPTFLAT","MULTIDRIVEN","LATCH")),log[-1150:])
    header=(d/"obj_dir/Vbank_joint___024root.h").read_text()
    src=main_source()
    for owner,name in (("mem","hidden"),("mem","cells"),("evidence","marks")):
        suffix=re.findall(r"\b(\w+__DOT__"+owner+r"__DOT__"+name+r")\b",header)
        need(len(suffix)==1,suffix)
        src=src.replace("MEM_"+name.upper(),suffix[0])
    (d/"trial.cpp").write_text(src)
    execute(d,"make","-j1","-C","obj_dir","-f","Vbank_joint.mk","OPT_FAST=-O2","Vbank_joint",timeout=130)
    return dict(split=split,inputs={n:sha(d/n) for n in files+["trial.cpp"]},version=execute(d,"verilator_bin","--version").strip(),options=cmd)
