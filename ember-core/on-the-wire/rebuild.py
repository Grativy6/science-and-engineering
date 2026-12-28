"""Optional fresh Linux layout, using already installed tools and user-supplied technology data."""
from pathlib import Path
import argparse, hashlib, os, shutil, subprocess as sp, sys, tempfile
from score import HOME, REC, get, read_layout, need

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bits",type=int,choices=(32,33))
    cli.add_argument("rate",type=int,choices=(2,4,8))
    cli.add_argument("liberty",type=Path)
    cli.add_argument("tech",type=Path)
    cli.add_argument("--work-root",type=Path,default=Path("/tmp"))
    cli.add_argument("--threads",type=int,default=4)
    cli.add_argument("--prepare-only",action="store_true")
    cli.add_argument("--initial",action="store_true")
    a=cli.parse_args()
    b,r=a.bits,a.rate
    tag=f"{b}x{r}"
    def cmd(*args):
        sp.run([sys.executable,"-B",*args],check=True)
    pins=get(HOME/"sources.json")
    def checked(f,h):
        need(hashlib.sha256(f.read_bytes()).hexdigest()==h,f)
        return f
    need(a.threads>0 and " " not in str(a.work_root.resolve()),"scratch or threads")
    home=Path(tempfile.mkdtemp(prefix="wire-",dir=a.work_root.resolve()))
    print("Scratch retained at",home,flush=True)
    root=home/"trials"
    (home/"tech").mkdir()
    for pin in pins["tech"]:
        shutil.copyfile(checked(a.tech/pin["name"],pin["sha256"]),home/"tech"/pin["name"])
    stage=HOME.parent/"photo-finish/stage.py"
    cmd(stage,root,"setup",checked(a.liberty,pins["cells.lib"]))
    checked(root/"pin.lib",pins["pin.lib"])
    first=REC/"layouts"/tag
    plan=first
    if not a.initial:
        for ver in ("repaired","revision-2","revision-3"):
            if (REC/ver/tag/"manifest.json").is_file():plan=REC/ver/tag
    if a.prepare_only:
        print("PASS library and platform",plan.at)
        return
    d=root/(tag+"-plain")
    if r==8:cmd(HOME.parent/"both-ends/stage.py",root,str(b))
    else:cmd(stage,root,str(b),str(r))
    cmd(HOME/"restore.py",root,str(b),str(r))
    cmd(HOME/"clocks.py",d)
    def run(script,label,**extra):
        n=str(a.threads)
        with (d/(label+".log")).open("x") as f:
            sp.run([os.environ.get("OPENROAD","openroad"),"-no_init","-no_splash","-threads",n,"-exit",HOME/(script+".tcl")],
                   cwd=d,stdout=f,stderr=sp.STDOUT,check=True,env=dict(os.environ,OMP_NUM_THREADS=n,OPENBLAS_NUM_THREADS="1",**extra))
    for script,label in [("place","place1"),("clock","clock2"),("global","global")]:run(script,label)
    strong=(plan/"changes.tcl").is_file()
    if strong:
        (d/"changes.tcl").write_bytes((plan/"changes.tcl").read_bytes())
        run("strengthen","strong")
    run("detailed" if strong else "detail","dr2")
    if plan is not first:
        fixes=(plan/"eco.tcl").read_text().split("{")[1].split("}")[0]
        dest=home/"redo"
        cmd(HOME/"reroute.py",root,dest,d.name,fixes)
        root=dest
        d=root/d.name
        run("reroute","dr2")
    run("extract","extract")
    cmd(HOME/"bracket.py",d)
    for label in ("slow","fast"):run("trial",label,TEST_SDC=label+".sdc")
    cmd(HOME/"replay.py",root,str(b),str(r))
    cmd(HOME/"geometry.py",d)
    cmd(HOME/"connectivity.py",d,d/"connectivity.json")
    row=read_layout(b,r,d)
    print(row)
    if not a.initial:need(row["passes"],"fresh layout did not close")
if __name__=="__main__":main()
