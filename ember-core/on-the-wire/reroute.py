from pathlib import Path
import shutil,sys
def clone(src,parent,changes):
    assert src.is_dir() and not parent.exists()
    parent.mkdir()
    for f in ("clock.sdc","clock2.log","clock_cones.txt","clock_cells.tcl","global.log","changes.tcl","strong.log","matched.json","sources.json","place1.log","physical.v","direct.v","margin.v","grt.odb","ready.odb","strong.odb","placed.odb"):
        if (src/f).is_file():(parent/f).hardlink_to(src/f)
    for f in ("dr2.log","extract.log","geometry.json","replay.json","drc.rpt"):
        if (src/f).is_file():shutil.copyfile(src/f,parent/("before-"+f))
    prior=src/("strong.odb" if (src/"strong.odb").exists() else "grt.odb")
    (parent/"original_guides.odb").hardlink_to(prior)
    (parent/"starting.odb").hardlink_to(src/"dr.odb")
    (parent/"eco.tcl").write_text("set repairs {"+changes+"}\n")
if __name__=="__main__":
    s,d=map(Path,sys.argv[1:3])
    d.mkdir(exist_ok=True)
    for f in ("cells.lib","pin.lib"):
        if not (d/f).is_file():(d/f).hardlink_to(s/f)
    clone(s/sys.argv[3],d/sys.argv[3],sys.argv[4])
