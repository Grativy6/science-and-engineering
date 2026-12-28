"""Judge the actual joined reader by its clocked history and nominal stored checks."""
from pair_build import *
CARD=bank_joint.CARD
GROUPS=(("early","fresh","even","mixed","joint"),("split",))
def parse(group,s):
    rows={};done=[]
    for line in s.splitlines():
        parts=line.split()
        if parts[0] in ("prime","PASS"):continue
        kind,key=parts[:2]
        if kind=="done":done.append(key);continue
        rows.setdefault(key,{}).setdefault(kind,[]).append(list(map(int,parts[2:])))
    expected_names={"early":"old hidden single companion mark two two_words","split":"separate half_even separate_old"}.get(group,group).split()
    need(done==expected_names and s.endswith("PASS "+group+"\n"),group)
    for key,z in rows.items():
        ask,h,c,bit,addr=z["begin"][0]
        cut,v0,u0,p0,v,u,p=z["flip"][0]
        need(cut==1436 and (v0^v,u0^u,p0^p)==(h,c,bit),key)
        t,hidden,cell,verify,writes,traps,requests,result,grant=z["finish"][0]
        need(grant==5121 and verify==writes,key)
        if key=="old":need(addr==0 and "use" not in z,"stale")
        else:
            need(z["use"]==[[1845111,1284,0,v,u,traps]],key)
            mismatch=(int(h).bit_count()^int(c).bit_count()^bit)&1
            if group=="split":mismatch=int((h.bit_count()&1 or c.bit_count()&1)!=0)
            need(mismatch==traps,key)
        if traps:
            need(z["veto"]==[[1845111,2492]] and t==1845112 and not requests and result==-1 and "token" not in z,key)
        else:
            stream=[a[2] for a in z["token"]];n=len(stream)
            need(stream==(list(CARD) if result else [0]),key)
            need((hidden,cell,writes)==(1696032*n+3107920*(n-1),2492*(n-1),2492*n),key)
            if result:need(z["result"]==[[0,1,1,2,0x21402],[1,1,1,0,0x21402],[2,0,0,0,0x1401]],key)
    return rows
def main(out):
    out.mkdir()
    result={};builds=[]
    for split,groups in enumerate(GROUPS):
        with tempfile.TemporaryDirectory(prefix="pair-ports-") as wd:
            d=Path(wd);builds.append(make(d,split))
            for group in groups:
                print("Running",group,flush=True)
                with (out/(group+".txt")).open("x") as f:
                    task=sp.run([d/"obj_dir/Vbank_joint",group],cwd=d,stdout=f,stderr=sp.STDOUT,timeout=140)
                s=(out/(group+".txt")).read_text()
                need(not task.returncode,s[-730:])
                result.update(parse(group,s))
                for line in s.splitlines():
                    if line.startswith("finish"):print(line,flush=True)
    for key in ("fresh","even","mixed","joint"):
        for fld in ("token","review","result"):
            need(result[key][fld]==result["fresh"][fld],key)
    save(out/"run.json",dict(builds=builds,results=result))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
