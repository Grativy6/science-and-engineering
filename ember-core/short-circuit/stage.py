"""Build the two-edge candidate using Against the Clock's unchanged tools."""
from pathlib import Path
import sys,shutil,json,subprocess as sp
HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"against-the-clock"))
import narrow,prepare
def stage(root,bits,version):
    d=root/f"{bits}x2-plain"
    d.mkdir()
    p=d/"src"
    import quick,scaled,ranked
    paths={"narrow":narrow,"quick":quick,"scaled":scaled,"ranked":ranked}[version].sources(bits,p)
    base=HERE/"recipes"/str(bits)
    for n in ("init.ys","load.constr"):shutil.copyfile(base/n,p/n)
    expected=(p/"init.ys").read_text().splitlines()[0].split()[2:]
    if expected!=[v.name for v in paths if v.suffix==".sv"]:raise ValueError("source list")
    with (d/"init.log").open("w") as out:
        sp.run(["yosys","-Q","-s","init.ys"],cwd=p,stdout=out,stderr=sp.STDOUT,check=True,timeout=1000)
if __name__=="__main__":
    root=Path(sys.argv[1])
    if sys.argv[2]=="setup":prepare.setup(root,Path(sys.argv[3]))
    else:stage(root,int(sys.argv[2]),sys.argv[3])
