"""Make the local rank offsets independent of earlier membership decisions."""
from pathlib import Path
import sys
from narrow import change,quarter,op,read
import scaled

def transform(n,s):
    if n=="phase.sv":
        # The shape family has widths 1..6. Use signed residuals for
        # eligibility. Do not use a wrapped unsigned rank for selection.
        s=change(s,"nw={24'd0,packet.width};","nw={29'd0,packet.width[2:0]};")
        s=s.replace("!chosen_shape && band_rank<","band_rank>=0 && band_rank<")
        s=s.replace("if(!chosen_shape)band_rank=band_rank-","band_rank=band_rank-")
        s=change(s,"shape='0;legal_shape=chosen_shape;",
                 "shape='0;legal_shape=chosen_shape && packet.width<=6;left_rank=left_rank & 63;")
        s=change(s,"room=1<<({24'd0,packet.width}-cut);","room=(1<<(nw-cut)) & 63;")
        s=s.replace("left_rank=left_rank-room;","left_rank=(left_rank-room) & 63;")
        s=s.replace("left_rank=left_rank-1;","left_rank=(left_rank-1) & 63;")
        # Once the interval is selected the largest offset is 269.
        for d,b in [("6*ys",6),("ys",3)]:
            for sign in ("/","%"):
                old="band_rank"+sign+("("+d+")" if b==6 else d)
                s=s.replace(old,op(9,b,"band_rank",d,sign=="%"))
    return scaled.transform(n,s)

def sources(bits,folder):
    files=quarter.sources(bits,folder,2)
    for f in files:
        if f.suffix==".sv":
            s=read(f);t=transform(f.name,s)
            if t!=s:f.write_text(t,encoding="utf8")
    return files

if __name__=="__main__":
    if sys.argv[1]=="ranked":
        from replay import test
        if sys.argv[2] not in ("bench","order","witness","damage","control"):raise ValueError("test")
        sys.argv.pop(1)
        test(sys.argv.pop(1),sys.modules[__name__])
    elif sys.argv[1] in ("32","33"):
        for path in sources(int(sys.argv[1]),Path(sys.argv[2])):print(path.name)
    else:raise SystemExit("Use 32 or 33 and a fresh export folder")
