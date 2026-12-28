"""Inspect internal writer state on the same pre-edge samples as the external traces."""
from echo_build import HERE,CORE,SHIFT,sources,need,sha,execute,save
from echo_report import row,load
from pathlib import Path
import tempfile,shutil,sys
ROOT=SHIFT/"echo-02"
PICK=[5,2,1,3,3,3,3,3,9,3]
def scoped(saved):
    probed={}
    text=(HERE/"echo_trace.sv").read_text()
    marker='            if(trial<10)$display("sample'
    need(text.count(marker)==1,"trace source")
    with tempfile.TemporaryDirectory(prefix="echo-scope-") as tmp:
        d=Path(tmp)
        for p in CORE:shutil.copyfile(p,d/p.name)
        for m in sorted(set(PICK)|{8}):
            if m<6:
                debug=",".join("dut.original.base."+k for k in ("cue","pending","primed","cv","qv"))
            else:
                debug="dut.latest.compressed.progress"
            probe='            if(trial<10)$display("inside '+' '.join(['%0d']*(3+len(debug.split(','))))+'",trial,old,frame,'+debug+');\n'
            (d/"scope.sv").write_text(text.replace(marker,probe+marker))
            execute(d,"iverilog","-g2012","-s","echo_trace",f"-Pecho_trace.MODE={m}","-o","sim",*sources().split(),"scope.sv")
            lines=execute(d,"vvp","sim").splitlines()
            active=None
            for line in lines:
                if line.startswith("inside "):
                    trial,old,step,*inside=map(int,line.split()[1:])
                    active=(trial,old,step)
                if line.startswith("sample "):
                    mode,t,h,j,*external=map(int,line.split()[1:])
                    need(mode==m and active==(t,h,j),"pairing")
                    key=row(m,t,h)
                    need(external==saved["episodes"][key]["trace"][j],"loading the probes changed a trace")
                    z=probed.setdefault(key,[])
                    need(j==len(z),"sequence");z.append(inside)
    return probed
def gather(saved,probed):
    panels=[]
    for t,v in enumerate(PICK):
        histories=[]
        for h in range(2):
            pair=[]
            for m in (v,8):
                key=row(m,t,h)
                x=saved["episodes"][key]
                debug=probed[key]
                need(len(debug)==len(x["trace"]),"timing")
                pair.append(dict(mode=m,inside=debug,samples=x["trace"],blink=x["starts"],spent=x["spent"]))
            histories.append(pair)
        panels.append(histories)
    # The quiet cue at 25 sets the shared flag. Old payload is observable
    # on the very next sample despite the actual cue being zero.
    old,new=panels[0][1]
    need(old["inside"][25]==[1,1,1,0,0],"stale state")
    need(old["inside"][26]==[0,1,1,1,0] and old["samples"][26][11]==1,"resurrection")
    need(new["inside"][26]==[1] and new["samples"][26][11]==0,"fresh")
    return dict(panels=panels,fields=saved["fields"],suffixes=saved["suffixes"])
if __name__=="__main__":
    saved=load(Path(sys.argv[1])/"episodes.json")
    states=scoped(saved)
    data=gather(saved,states)
    save(Path(sys.argv[2]),data)
    print("PASS",len(states),"instrumented sequences",sum(map(len,states.values())),"matching external frames",len(data["panels"]),"selected comparisons")
