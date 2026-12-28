"""Specialize only the private single-width replay. Reduce mass units exactly."""
from narrow import change,quarter,op,read
import quick

def quotient(x,d):
    # 14 significant numerator bits. For 15<=d<=109, a common shift
    # of 21 suffices. d is constant after elaborating the seven rows.
    return f"((32'(14'($unsigned({x}))) * ((32'd2097152+({d})-1)/({d}))) >> 21)"

def transform(n,s):
    if n=="resolve.sv":
        s=change(s,"recover #(.BITS(BITS)) replay_phase(",
                 "recover #(.BITS(BITS),.SINGLE_WIDTH(1)) replay_phase(")
    if n=="phase.sv":
        s=change(s,"module recover #(parameter integer BITS=32)(",
                   "module recover #(parameter integer BITS=32, SINGLE_WIDTH=0)(")
        if "spare_column=" in s: # Compact. Alignment uses shifts.
            s=change(s,"spare_column=index/(h==0 ? 13'd1 : h);",
                       "spare_column=SINGLE_WIDTH!=0 ? 13'd0 : index/(h==0 ? 13'd1 : h);")
        else: # General. Preserve the full quotient on aligned groups.
            s=change(s,"f=index-column*h;",
                     "f=(SINGLE_WIDTH!=0 && band) || h==0 ? index : index%(h>0?h:13'd1);")
            s=change(s,"w={5'b0,packet.width}+column;",
                     "w={5'b0,packet.width}+(SINGLE_WIDTH!=0 ? 13'd0 : column);")
        # tag 9 uses the original number, never the spare or aligned column.
        s=change(s,"period_value,phase_number,","period_value,phase_number,mass_y,")
        s=change(s,".phase_number((band||aligned)",".mass_y(original[8:0]),.phase_number((band||aligned)")
        s=change(s,"g=tag==9?150*y+40*((y+k-1)/k):0;",
                 "g=15*{23'd0,mass_y}+4*"+op(10,3,"{23'd0,mass_y}+k-1","k")+";")
        s=change(s,"(g+150*i+39)/(150*i+40)",quotient("g+15*i+3","15*i+4"))
        s=change(s,"(g-40*turn)/150",quotient("g-4*turn","15"))
        s=change(s,"150*n+40*((n+i-1)/i)!=g","15*n+4*((n+i-1)/i)!=g")
    return quick.transform(n,s)

def sources(bits,folder):
    files=quarter.sources(bits,folder,2)
    for f in files:
        if f.suffix==".sv":
            s=read(f);t=transform(f.name,s)
            if t!=s:f.write_text(t,encoding="utf8")
    return files
