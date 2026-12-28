"""Same guide image. One common scan and replay budget. Two or four events."""
from original import *
import banks

# Generated once from the proof of the longest joint path. No new data port.
PEAK={32:1852,33:1833}


def timebook(bits,rate,joint=True,cut=0):
    work=(PEAK[bits]+(30 if bits==32 else 33) if joint else
          edges.times(bits,True)["raw"])-cut
    rise=(work+rate-1)//rate
    return dict(work=work,capture=rise+1,ready=rise+2,reply=rise+11)


def share(s,bits):
    s=change(s,"""                  if(finished)begin
                      if(!found || !drained || cursor!=expected_end)bad<=1;
                      stage<=REPLAY;
                  end""","""                  // Reuse a completed scan's idle time for private recovery.
                  // If the deadline itself arrives first, fail on the same
                  // schedule. Errored, poisoned or missing work cannot hang.
                  if(finished)begin
                      bad<=1;stage<=DIVIDE;
                  end else if(drained)begin
                      if(!found || cursor!=expected_end)bad<=1;
                      stage<=REPLAY;
                  end""")
    s=change(s,f"if(phase_index=={REPLAY[bits]-1})begin","if(finished)begin")
    s=change(s,f"The same {REPLAY[bits]} edges are spent on every word. A",
             "The scan timer now ends both tasks. A")
    return s


def sources(bits,folder,rate,joint=True,cut=0):
    files=guide.sources(bits,folder)
    for name in ("prefix.sv","windows.sv","skip.sv","resolve.sv","top.sv"):
        p=folder/name
        s=read(p)
        if name=="top.sv":
            s=banks.top(s,rate)
            # The exact change from searching to recovery stays private.
            s=change(s,"    wire start=stage==0;", """    wire [2:0] private_stage;
    assign stage=private_stage==7 ? 3'd1 : private_stage;
    wire start=private_stage==0;""")
            s=change(s,".stage(stage)",".stage(private_stage)")
        else:
            if name=="resolve.sv":
                s=edges.resolve(s)
                if joint:s=share(s,bits)
            if name=="prefix.sv" and joint:
                s=change(s,f"integer EDGES={EDGES[bits]};",f"integer EDGES={PEAK[bits]+3-cut};")
            s=banks.private(name,s,bits,rate)
        p.write_text(s,encoding="utf8")
    return files


def build(tmp,bits,rate,cpp,modify=None,joint=True,cut=0):
    tmp.mkdir(exist_ok=True)
    src=tmp/"src"
    files=sources(bits,src,rate,joint,cut)
    if modify:modify(src)
    return old.build(tmp,bits,"first_light",list(map(str,files+[cpp])),
                     ("-CFLAGS",f"-DEVENTS={rate}"))


def run_all(fn):
    with tempfile.TemporaryDirectory(prefix="quarter-turn-") as tmp:
        rows=[fn(Path(tmp)/f"{bits}-{rate}",bits,rate) for bits in (32,33) for rate in (2,4)]
    if len(sys.argv)==2:
        with Path(sys.argv[1]).open("x",encoding="utf8") as f:json.dump(rows,f,indent=1)


if __name__=="__main__":
    if len(sys.argv)!=4 or sys.argv[2] not in ("2","4") or sys.argv[1] not in ("32","33"):
        raise SystemExit("Use 32 or 33, then 2 or 4 clock events per period and a fresh directory")
    for f in sources(int(sys.argv[1]),Path(sys.argv[3]),int(sys.argv[2])):print(f.name)
