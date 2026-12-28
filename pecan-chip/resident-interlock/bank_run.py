"""Temporary build and checked single-thread simulation. Outputs stay on Linux."""
from bank_source import *
def parse(raw):
    result={}
    for line in raw.splitlines():
        fields=line.split()
        need(fields[0] in ("sample","hit","pair","step","loss","neighbor","PASS"),line)
        result.setdefault(fields[0],[]).append(list(map(int,fields[1:])))
    need(result.get('PASS')==[[]],"test completion")
    need([r[:3] for r in result["pair"]]==[[1,0,3],[0,3,1]],"pair schedule")
    H=1284**2+1208**2
    for i,z in enumerate(result["step"]):
        fused,cut,t,clocks,embed,mh,mc,ph,pc,n1,n2,w,l,a,dh,dc=z
        need([fused,cut,t]==[[1,0,0],[1,0,1],[1,0,2],[0,3,0]][i],"steps")
        need((mh,mc,ph,pc)==((H,2492,0,0) if not t else (0,0,H,2492)),"recurrence count")
        need((embed,n1,n2,w,l,a)==(1284*136,1208*1284,120*1208,2492,480,1),"row counts")
        need(embed+mh+ph+n1+n2==19914304//4,"dot")
        if not i:need((dh,dc)==(H,2492),"poison actually read")
    for fused,cut,length,count,tokens in result["pair"]:
        need(count==sum(q[3] for q in result["step"] if q[0]==fused) and tokens==1,"clock samples")
    expected=[(1,0,0,137,1),(2,0,0,1421,6),(3,0,1284,0,1),(4,0,1284,0,1),
              (5,0,1284,1283,1),(6,0,2492,1207,1),(7,1,0,1421,6),(8,1,1284,0,1)]
    for a,(case,cycles,t,unit,col,stage,val,alarm,age) in zip(expected,result["hit"],strict=True):
        need((case,t,unit,col,stage)==a and alarm==age==0 and val>=0x7fc10000,(a,case,t,unit,col,stage,val,alarm,age))
    need(result["neighbor"][0][1:]==[1,0,-1],"fresh wrong row")
    need([(z[0],z[3],z[4],z[5]) for z in result["loss"]]==[(0,0,0,0),(5,0x3e800000,1,1),(9,0x3e800000,1,0)],"lost stores")
    return result
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="two-memories-") as td:
        d=Path(td)
        meta=make(d,(HERE/"bank_trial.cpp").read_text())
        print("Built",meta["version"],flush=True)
        with (out/"transcript.txt").open("x") as stream:
            cmd=sp.run([d/"obj_dir/Vbank_probe"],stdout=stream,stderr=sp.STDOUT,cwd=d,timeout=184)
        data=(out/"transcript.txt").read_text()
        need(not cmd.returncode,data[-870:])
        parsed=parse(data)
        save(out/"run.json",dict(meta=meta,trace=parsed))
        print(data[-835:],flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
