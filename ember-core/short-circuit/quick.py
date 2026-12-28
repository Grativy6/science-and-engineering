"""Shorter arithmetic in the certificate, owner selection and digit paths."""
from narrow import op,change,read,quarter,transform as first_pass

def transform(n,s):
    if n=="phase.sv":
        # Decode each of the six digits from the index directly. The divisor
        # folds to an elaboration constant in each copy of the loop.
        factor="3**(j<6 ? 5-j : 0)"
        digit=op(13,2,op(13,8,"index",factor),"3",True)
        s=change(s,"choice=(j==6)?0:code%3;\n                if(j!=6)code=code/3;",
                 f"choice=(j==6)?0:{digit};")
        s=s.replace("p,q,code,choice","p,q,choice").replace("code=delta;","")
        s=s.replace("offset=(i-y%i)%i;",f"offset={op(9,3,'y','i',True)};offset=offset==0?0:i-offset;")
        s=s.replace("(y+w)%i",op(10,3,"y+w","i",True))
        s=s.replace("(w-offset)/i",op(8,3,"w-offset","i"))
        s=s.replace("t*i-y%i","t*i-"+op(9,3,"y","i",True))
    if n=="gate.sv":
        # Even the unconstrained fields have n<=510, cap<=518. Keep the
        # signed guard for nonpositive capacities outside the narrowed op.
        s=change(s,"(n+cap-1)/cap",op(11,10,"n+cap-1","cap"))
        s=change(s,"(150*n+40*t+125*((t+1)/2)+999)/1000",
                 op(17,10,"150*n+40*t+125*((t+1)/2)+999","1000"))
        s=change(s,"(yy+period*256-a)%period",op(18,9,"yy+period*256-a","period",True))
    if n=="resolve.sv":
        # A direct position outside width fails closed. n<=8 even for
        # p=0, q=7. ord>=2048 forces pos>=256 and cannot pass the test.
        s=change(s,"pos=ord/n;",f"pos=ord<0||ord>=2048 ? 256 : {op(11,4,'ord','n')};")
        s=change(s,"first=low+ord%n;",f"first=low+{op(11,4,'ord','n',True)};")
        s=change(s,"first=(j-y%j)%j;",f"first={op(9,4,'y','j',True)};first=first==0?0:j-first;")
        s=change(s,"x%j",op(9,4,"x","j",True))
        s=change(s,"(width-first)/j",op(8,4,"width-first","j"))
    return first_pass(n,s)

def revise(files):
    for f in files:
        if f.suffix!=".sv":continue
        s=read(f);t=transform(f.name,s)
        if t!=s:f.write_text(t,encoding="utf8")
    return files

def sources(bits,folder):
    return revise(quarter.sources(bits,folder,2))
