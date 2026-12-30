"""Build the display variant without edits to the release baselines."""
from pathlib import Path
import hashlib,sys
L=Path(__file__).resolve().parent
OLD=L/'baseline' if (L/'baseline').is_dir() else L.parent/'on-the-die'
CORE=OLD if (L/'baseline').is_dir() else L.parent/'at-retirement'
MATH=OLD if (L/'baseline').is_dir() else L.parents[1]/'ember-core'
def inputs():
    return [OLD/x for x in ('review_cpu.sv','local_review.sv','frames.py','test_vectors.py','compile.sh','BearSSL-LICENSE.txt')]+[OLD/'firmware'/n for n in ('verify.c','string.h','stdlib.h','start.S','link.ld','memory.c')]+[MATH/'math_unit.sv']+[CORE/n for n in ('offer.sv','ember_offer_core.sv','retirement_gate.sv','ember_pecan.sv')]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pins():
    if not __debug__:raise RuntimeError('Use assertions')
    assert [s.split() for s in (L/'inputs.sha256').read_text().splitlines()]==[[sha(f),f.name] for f in inputs()]
def swap(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def cpu():
    s=(OLD/'review_cpu.sv').read_text()
    s=swap(s,'module review_cpu(','''module display_cpu(
    input wire resume_key, output reg paused,
    output wire char_out,hash_out,seal_out,output wire [7:0] tx_byte,''')
    s=swap(s,'    integer j;', '''    wire io_commit=running && !paused && !bad && !(|pc[1:0]) && !(|pc[31:15]) && ticks!=60000000 &&
                   op==7'h23 && f==2;
    assign char_out=io_commit && addr==32'h40004;
    assign hash_out=io_commit && addr==32'h40008;
    assign seal_out=io_commit && addr==32'h4000c;
    assign tx_byte=b[7:0];
    integer j;''')
    s=swap(s,'            else begin\n              store=1;', '''            else if(f==2 && (addr==32'h40004 || addr==32'h40008 || addr==32'h4000c)) store=0;
            else begin
              store=1;''')
    s=swap(s,'            pc<=0;done<=0;', '            paused<=0;pc<=0;done<=0;')
    s=swap(s,'            if(mail_write)mail[lane]<=payload;','')
    s=swap(s,'        end else if(running)begin','''        end else if(paused)begin
            if(mail_write)mail[lane]<=payload;
            if(resume_key)paused<=0;
        end else if(running)begin''')
    s=swap(s,'                pc<=next_pc;', '                if(seal_out)paused<=1;\n                pc<=next_pc;')
    return s
if __name__=='__main__':
    pins()
    p=L/'display_cpu.sv'
    if '--build' in sys.argv and not p.exists():p.write_bytes(cpu().encode())
    assert p.read_text()==cpu()
    print('PASS processor source pins and display derivation')
