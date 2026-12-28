"""Reproduce the four design exports and coarse synthesis in a new workspace."""
from pathlib import Path
import sys,hashlib,subprocess as sp,tempfile,shutil,time,json,os
HERE=Path(__file__).resolve().parent

sys.path.insert(0,str(HERE.parent/"quarter-turn"))
import quarter

PIN="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def setup(root,liberty):
    if digest(liberty)!=PIN:raise ValueError("use the pinned typical library")
    root.mkdir(exist_ok=False)
    shutil.copyfile(liberty,root/"cells.lib")
    shutil.copyfile(HERE/"four.v",root/"four.v")
    remove_default(root)


def remove_default(root):
    lib=(root/"cells.lib").read_text()
    lines=[l for l in lib.splitlines(True) if l.strip().startswith("default_wire_load ")]
    if len(lines)!=1:raise ValueError("wire load declaration")
    (root/"pin.lib").write_text(lib.replace(lines[0],""))


def export(root,bits,rate):
    dest=root/f"{bits}x{rate}-plain"
    dest.mkdir()
    p=dest/"src"
    rtl=quarter.sources(bits,p,rate)
    sources=[v.name for v in rtl if v.suffix==".sv"]
    (p/"load.constr").write_text("set_driving_cell BUF_X1\nset_load 5\n")
    script=f"""read_verilog -sv {" ".join(sources)}
chparam -set BITS {bits} first_light
synth -flatten -top first_light -noabc -noshare -run begin:fine
opt -fast -full
memory_map
opt -full
wreduce
opt_clean
stat -width
write_rtlil ../coarse.il
write_json ../coarse.json
"""
    (p/"init.ys").write_text(script)
    return dest


def prepare(root,bits,rate):
    dest=export(root,bits,rate)
    with (dest/"init.log").open("w") as f:
        sp.run(["yosys","-Q","-s","init.ys"],cwd=dest/"src",stdout=f,stderr=sp.STDOUT,check=True,timeout=900)


def compare(root):
    rows={}
    for f,key in PINS.items():
        if digest(INPUTS/f)!=key:raise ValueError(f)
    if digest(root/"cells.lib")!=PINS["cells.lib"]:raise ValueError("local copy")
    with tempfile.TemporaryDirectory(prefix="timing-check-") as t:
        for b in (32,33):
            for r in (2,4):
                d=export(Path(t),b,r)
                files={}
                for item in (d/"src").iterdir():
                    if digest(item)!=digest(root/d.name/"src"/item.name):raise ValueError(str(item))
                    files[item.name]=digest(item)
                rows[d.name]=files
                print("PASS",d.name,len(files),"identical inputs")
    return rows


if __name__=="__main__":
    what=sys.argv[1]
    root=Path(sys.argv[2]).resolve()
    if what=="prepare":prepare(root,int(sys.argv[3]),int(sys.argv[4]))
    elif what=="setup":setup(root,Path(sys.argv[3]))
    elif what=="compare":
        hashes=compare(root)
        with Path(sys.argv[3]).open("x") as out:json.dump(hashes,out,indent=1)
    elif what=="pins":remove_default(root)
    else:raise ValueError(what    if digest(root/"cells.lib")!=PIN:raise ValueError("library")
    with tempfile.TemporaryDirectory(prefix="timing-check-") as t:
        for b in (32,33):
            for r in (2,4):
                d=export(Path(t),b,r)
                files={}
                for item in (d/"src").iterdir():
                    if digest(item)!=digest(root/d.name/"src"/item.name):raise ValueError(str(item))
                    files[item.name]=digest(item)
                rows[d.name]=files
                print("PASS",d.name,len(files),"identical inputs")
    return rows


if __name__=="__main__":
    what=sys.argv[1]
    root=Path(sys.argv[2]).resolve()
    if what=="prepare":prepare(root,int(sys.argv[3]),int(sys.argv[4]))
    elif what=="setup":setup(root)
    elif what=="compare":
        hashes=compare(root)
        with Path(sys.argv[3]).open("x") as out:json.dump(hashes,out,indent=1)
    elif what=="pins":remove_default(root)
    else:raise ValueError(what)
