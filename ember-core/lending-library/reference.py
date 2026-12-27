"""Local public-shape test data. Values and purposes are independent."""
from pathlib import Path
import tempfile,shutil,subprocess as sp,sys,json
HERE=Path(__file__).resolve().parent
SOURCES=["../three-bits-home/tray.sv","recipes.sv","librarian.sv"]
LABELS=["Peaches per tray","Peaches to pack","Trays per crate","Grams per peach",
        "Empty tray (g)","Empty crate (g)","Milk on hand (mL)","Milk per serving (mL)",
        "Servings needed","Carton size (mL)"]
TOOLS=["Pack","Crates","Weigh","Dispatch","Breakfast","Shopping"]
VALUES=[6,17,2,150,40,125,620,150,5,1000]
RANGES=[(1,7),(0,255),(1,8),(1,500),(0,1000),(0,1000),(0,1000),(1,500),(1,31),(1,1000)]
READS=[(0,1),(0,1,2),(0,1,3,4),(0,1,2,3,4,5),(6,7),(6,7,8,9)]
TYPES=[sum(1<<j for j in range(6) if i in READS[j]) for i in range(10)]

def need(ok,why):
    if not ok:raise ArithmeticError(why)
def call(tmp,*args,timeout=180):
    r=sp.run(args,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=timeout)
    if r.returncode:raise RuntimeError(r.stdout[-1550:])
    return r.stdout
def prepare(tmp,names):
    for p in names:shutil.copyfile(HERE/p,tmp/Path(p).name)
    return [Path(p).name for p in names]
def initial():
    return [((scope-(8 if j==0 else 0))<<10)|(v+1)
            for j,(v,scope) in enumerate(zip(VALUES,TYPES))]
def legal(i,word):
    v=(word&1023)-1
    return RANGES[i][0]<=v<=RANGES[i][1] and 0<=word<65536 and not ((word>>10)&~TYPES[i])
def expected(words,job):
    if not 0<=job<6:return None
    for i in READS[job]:
        if not legal(i,words[i]) or not ((words[i]>>(job+10))&1):return None
    v=[(x&1023)-1 for x in words]
    def roundup(a,b):return -(-a//b)
    if job>=4:
        if job==4:return divmod(v[6],v[7])
        return (roundup(max(0,v[7]*v[8]-v[6]),v[9]),0)
    trays=roundup(v[1],v[0])
    if job==0:return (trays,trays*v[0]-v[1])
    if job==2:return (v[1]*v[3]+trays*v[4],0)
    crates=roundup(trays,v[2])
    if job==1:return (crates,crates*v[2]-trays)
    return (crates,roundup(v[1]*v[3]+trays*v[4]+crates*v[5],1000))
def main(fn):
    with tempfile.TemporaryDirectory(prefix="checkout-lab-") as name:out=fn(Path(name))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(out,f,indent=1)
