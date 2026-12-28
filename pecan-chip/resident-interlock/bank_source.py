"""Temporary instrumentation of the original 20M RTL. No external models or images."""
from pathlib import Path
import sys,re,os,json,subprocess as sp,shutil,tempfile
from echo_build import HERE,SHIFT,need,sha,save,execute,prepare
from stamp_root import change
ROOT=SHIFT/"banks-01"
CORE=HERE.parents[1]/"ember-core"
MODEL=CORE/"whole-model"
ORIGINAL=[CORE/"ember_core.sv",CORE/"math_unit.sv",CORE/"first-layer/row_math.sv",
          MODEL/"piece_picker.sv",MODEL/"whole_ember.sv"]
TESTS=[HERE/"bank_guard.sv",HERE/"bank_probe.sv"]
def instrument(src):
    for old,new in (
        ("module whole_ember(","module whole_ember(\n    input wire [3:0] fault,"),
        ("wire read_bank=recurrent?bank:!bank;","wire read_bank=(recurrent?bank:!bank)^(fault==3);"),
        ("(stage==DOT && read_idx<2492)?read_idx:12'd0,hidden_out,cell_out,hread,cread);",
         """fault==4?12'd1284:fault==10?12'd1:
        (stage==DOT && read_idx<2492)?read_idx:12'd0,hidden_out,cell_out,hread,cread,fault);"""),
        ("wire [31:0] vector=recurrent ? (time_index==0?0:hread) :",
         """wire h_enabled=time_index!=0 || fault==1;
    wire c_enabled=time_index!=0 || fault==2;
    wire [31:0] vector=recurrent ? (h_enabled?hread:0) :"""),
        ("wire [31:0] previous=time_index==0?0:cread;","wire [31:0] previous=c_enabled?cread:0;"),
        ("input wire [31:0] h,c,output wire [31:0] qh,qc","input wire [31:0] h,c,output wire [31:0] qh,qc,input wire [3:0] fault"),
        ("reg [31:0] hidden[0:4983],cells[0:4983];",
         """reg [31:0] hidden[0:4983] /*verilator public_flat_rw*/;
    reg [31:0] cells[0:4983] /*verilator public_flat_rw*/;"""),
        ("always @(posedge clk)if(we)begin hidden[wr]<=h;cells[wr]<=c;end",
         """wire wh=we && fault!=5 && fault!=6 && fault!=8 && fault!=9;
    wire wc=we && fault!=5 && fault!=6 && fault!=7 && fault!=8;
    always @(posedge clk)begin
        if(wh) hidden[wr]<=h;
        if(wc) cells[wr]<=c;
    end""")):
        src=change(src,old,new)
    return src
def generate(d):
    for f in ORIGINAL+TESTS:
        body=f.read_text(encoding="utf8")
        if f==ORIGINAL[-1]:body=instrument(body)
        (d/f.name).write_text(body,encoding="utf8",newline="\n")
    return [f.name for f in ORIGINAL+TESTS]
def make(d,source):
    files=generate(d)
    opts=["verilator_bin","--cc","-Wno-fatal","-Wno-WIDTH","--savable","--top-module","bank_probe",
        "--exe","bank_trial.cpp","-CFLAGS","-O2 -std=c++17",*files]
    report=execute(d,*opts)
    need("UNOPTFLAT" not in report and "MULTIDRIVEN" not in report,report[-660:])
    hdr=(d/"obj_dir/Vbank_probe___024root.h").read_text()
    for name in ("hidden","cells"):
        m=re.findall(r"\b(\w+__DOT__mem__DOT__"+name+r")\b",hdr)
        need(len(m)==1,(name,m));source=source.replace("MEM_"+name.upper(),m[0])
    (d/"bank_trial.cpp").write_text(source)
    execute(d,"make","-j1","-C","obj_dir","-f","Vbank_probe.mk","OPT_FAST=-O2","Vbank_probe",timeout=105)
    return dict(source={p.name:sha(p) for p in ORIGINAL+TESTS+[HERE/"bank_trial.cpp"]},
        build={p:sha(d/p) for p in files+["bank_trial.cpp"]},
        version=execute(d,"verilator_bin","--version").strip(),options=opts)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);files=generate(d)
        print(execute(d,"verilator_bin","--cc","-Wno-fatal","-Wno-WIDTH","--savable","--top-module","bank_probe",*files)[-640:])
        hdr=(d/"obj_dir/Vbank_probe___024root.h").read_text()
        print(*[x for x in hdr.splitlines() if "__DOT__mem__DOT__" in x and ("hidden" in x or "cells" in x)])
