"""Generate a two-edge candidate from the unchanged Quarter Turn reader."""
from pathlib import Path
import json,sys,tempfile
HERE=Path(__file__).resolve().parent
Q=HERE.parent/"quarter-turn"
sys.path.insert(0,str(Q))
import quarter
from quarter import old,change,read,need,PEAK,timebook

def op(a,b,x,y,rem=False):
    # A concatenation is self-determined in Verilog. This prevents a
    # surrounding integer assignment from widening the division again.
    sign="%" if rem else "/"
    return f"{{{32-max(a,b)}'d0,({a}'($unsigned({x})) {sign} {a}'({b}'($unsigned({y}))))}}"

def skip(s):
    # Up to 260 start positions, four waits of at most eight and width <= 6.
    # For k=1..7, (-s) mod k = 0 for residue 0, else k - residue.
    s=change(s,"integer j0,left_wait,right_wait,row_wait,gap,far_gap,v;",
             "integer j0,left_wait,right_wait,row_wait,gap,far_gap,v,r0,r1;")
    s=change(s,"left_wait=8;right_wait=8;row_wait=0;","left_wait=8;right_wait=8;row_wait=0;r0=0;r1=0;")
    s=change(s,"gap=(j0-(s%j0))%j0;",f"r0={op(9,3,'s','j0',True)};gap=r0==0?0:j0-r0;")
    s=change(s,"far_gap=(j0-((s+width_arg)%j0))%j0;",
             f"r1={op(9,3,'s+width_arg','j0',True)};far_gap=r1==0?0:j0-r1;")
    s=change(s,"leap=s+(v>row_wait?v:row_wait);",
             "leap={23'd0,s[8:0]}+(v>row_wait?v:row_wait);")
    s=change(s,"first[k]=(k-f%k)%k;",f"first[k]={op(9,3,'f','k',True)};first[k]=first[k]==0?0:k-first[k];")
    s=s.replace("(w+f)%k",op(9,3,"w+f","k",True))
    s=change(s,"(ceiling-first[k])/k",op(4,3,"ceiling-first[k]","k"))
    return s.replace("(floor_k-first[k]+k-1)/k",op(6,3,"floor_k-first[k]+k-1","k"))


def phase(s):
    # A 13-bit member rank is reduced by nonnegative subtractions.
    # Within a selected block ys is 1..6 and here < 6*ys.
    s=s.replace("band_rank%(6*ys)",op(13,6,"band_rank","6*ys",True))
    s=s.replace("band_rank/(6*ys)",op(13,6,"band_rank","6*ys"))
    s=s.replace("here/ys",op(6,3,"here","ys"))
    s=s.replace("here%ys",op(6,3,"here","ys",True))
    s=s.replace("band_rank/ys",op(13,3,"band_rank","ys"))
    s=s.replace("band_rank%ys",op(13,3,"band_rank","ys",True))
    s=s.replace("(y+k-1)/k",op(10,3,"y+k-1","k"))
    s=s.replace("(g+150*i+39)/(150*i+40)",op(17,11,"g+150*i+39","150*i+40"))
    s=s.replace("(g-40*turn)/150",op(17,8,"g-40*turn","150"))
    s=s.replace("(n+i-1)/i",op(11,3,"n+i-1","i"))
    # Reject impossible digits after decoding six ternary axes.
    s=s.replace("code%3",op(13,2,"code","3",True))
    s=s.replace("code/3",op(13,2,"code","3"))
    return s


def front(s):
    s=s.replace("7424/(limit>0?limit:1)",op(13,9,"7424","limit>0?limit:1"))
    s=s.replace("(14*p+5+distance-1)/distance",op(8,3,"14*p+5+distance-1","distance"))
    s=s.replace("(first_y+15*mm+3)/(15*mm+4)",op(13,7,"first_y+15*mm+3","15*mm+4"))
    s=s.replace("(dm*(15*mm+4)-mm+1+delta-1)/(delta>0?delta:1)",
                op(14,3,"dm*(15*mm+4)-mm+1+delta-1","delta>0?delta:1"))
    return s


def transform(n,s):
    if n=="skip.sv":return skip(s)
    if n=="phase.sv":return phase(s)
    if n=="prefix.sv":return front(s)
    if n=="windows.sv":
        return s.replace("(gap+slope-1)/(slope>0?slope:1)",op(10,4,"gap+slope-1","slope>0?slope:1")).replace("(255+y)/(q>0?q:1)",op(10,3,"255+y","q>0?q:1"))
    if n=="bundle.sv":
        return s.replace("m=n/den;",f"m={op(19,11,'n','den')};")
    return s


def sources(bits,folder):
    need(bits in (32,33),"specialization")
    files=quarter.sources(bits,folder,2)
    for f in files:
        if f.suffix!=".sv":continue
        s=read(f);t=transform(f.name,s)
        if t!=s:f.write_text(t,encoding="utf8")
    return files


if __name__=="__main__":
    for v in sources(int(sys.argv[1]),Path(sys.argv[2]).resolve()):print(v.name)
