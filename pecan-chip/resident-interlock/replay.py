"""Public PECAN resident bench. Python 3.12. Never needs trained weights."""
from pathlib import Path, PurePosixPath
import argparse,contextlib,hashlib,os,shutil,subprocess,sys,tempfile,zipfile

HERE=Path(__file__).resolve().parent
LABS={
    "identity":"../still-ember/replay.py", "loader":"demo.py", "memory":"echo_replay.py",
    "scope":"scope_review.py", "roles":"role_review.py", "button":"review_results.py",
    "feedback":"wire_results.py", "freshness":"stamp_results.py", "stop":"hold_results.py",
    "names":"job_results.py", "pieces":"writer_results.py", "banks":"bank_results.py",
    "pair":"pair_results.py", "event":"post_results.py", "bell":"bell_results.py",
    "receipt":"ink_results.py", "deadline":"ceiling_results.py", "outlet":"edge_results.py",
    "placement":"anchor_results.py","press":"press_results.py","click":"click_results.py","light":"light_results.py","settle":"settle_results.py","gap":"gap_results.py","pilot":"pilot_results.py","rails":"rails_results.py","catchup":"catchup_results.py","atlamp":"atlamp_results.py","gleam":"gleam_results.py","lampname":"lampname_results.py","socket":"socketlab_results.py","tile":"../tiny-tapeout/replay.py","room":"../room-for-ember/replay.py","tags":"../two-nametags/replay.py","voices":"../anyone-else/replay.py","third":"../third-handoff/replay.py","fourth":"../fourth-handoff/replay.py","every":"../every-handoff/replay.py","five":"../all-five/replay.py","far":"../the-far-end/replay.py","static":"../a-little-static/replay.py","bit":"../one-bit-in/replay.py","turn":"../made-this-turn/replay.py","retire":"../at-retirement/replay.py","no":"../still-no/replay.py","key":"../your-key/replay.py","die":"../on-the-die/replay.py","tap":"../before-the-tap/replay.py","pixel":"../telltale-pixel/replay.py","index":"bench.py",
}
def require(ok,msg):
    if not ok:raise ValueError(msg)
@contextlib.contextmanager
def evidence():
    expected={}
    for line in (HERE/"evidence.sha256").read_text(encoding="ascii").splitlines():
        pin,member=line.split("  ",1)
        require(member not in expected and len(pin)==64,"bad evidence entry")
        expected[member]=pin
    with tempfile.TemporaryDirectory(prefix="pecan-public-") as td:
        root=Path(td)
        with zipfile.ZipFile(HERE/"evidence.zip") as z:
            require(len(z.namelist())==len(expected) and set(z.namelist())==set(expected),"incomplete bundle")
            require(sum(f.file_size for f in z.infolist())<96*1024*1024,"bundle too large")
            for key,pin in expected.items():
                name=PurePosixPath(key)
                require(name.parts[0] in ("lab","still") and name.suffix in (".txt",".json",".sv")
                        and ".." not in name.parts and "\\" not in key and ":" not in key,"record path")
                data=z.read(key)
                require(hashlib.sha256(data).hexdigest()==pin,key)
                out=root/name
                out.parent.mkdir(exist_ok=True,parents=True)
                with out.open("xb") as h:h.write(data)
        previous=os.environ.get("PECAN_DATA")
        os.environ["PECAN_DATA"]=str(root)
        try:yield root
        finally:
            if previous is None:os.environ.pop("PECAN_DATA",None)
            else:os.environ["PECAN_DATA"]=previous
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lab",choices=LABS,action="append",help="select one or more scenarios")
    ap.add_argument("--rtl",action="store_true",help="also rebuild each selected hardware experiment with the matching Linux tools")
    ap.add_argument("--tools",type=Path,help="folder with pinned cells.lib and logic.deb for fresh synthesis")
    ap.add_argument("--show",help="print one text record from evidence.sha256")
    args=ap.parse_args()
    if args.tools:os.environ["PECAN_TOOLS"]=str(args.tools.resolve())
    chosen=list(dict.fromkeys(args.lab or LABS))
    if args.rtl and set(chosen)-{"loader","index","tile","room","tags","voices","third","fourth","every","five","far","static","bit","turn","retire","no","key","die","tap","pixel"}:
        t=Path(os.environ.get("PECAN_TOOLS",".")).resolve()
        os.environ["PECAN_TOOLS"]=str(t)
        require(all((t/k).is_file() for k in ("cells.lib","logic.deb")),"Use --tools as described in README.md.")
    with evidence() as root:
        if args.show:
            with zipfile.ZipFile(HERE/"evidence.zip") as bundle:
                require(args.show in bundle.namelist(),"unknown evidence member")
            sys.stdout.write((root/args.show).read_text(encoding="utf8"));return
        for lab in chosen:
            p=(HERE/LABS[lab]).resolve()
            a=[sys.executable,"-B","-u",p]
            if lab=="loader" and not shutil.which("iverilog"):
                require(not args.rtl,"Icarus Verilog required for --rtl")
                import json
                r=json.loads((root/"lab/interlock-01/demo.json").read_bytes())
                html=(HERE/"page.in").read_text(encoding="utf8").replace("__DATA__",json.dumps(r,separators=(",",":")))
                require(html==(HERE/"Break-Before-Make.html").read_text(encoding="utf8"),"loader viewer")
                print("PASS loader viewer from archived timelines. Icarus unavailable, skipped compilation.",flush=True)
                continue
            if args.rtl and lab not in ("loader","index"):a.append("--all")
            print("Checking",lab,flush=True)
            subprocess.run(a,cwd=p.parent,check=True)
    print("PASS",len(chosen),"entries. Temporary records released.")
if __name__=="__main__":main()
