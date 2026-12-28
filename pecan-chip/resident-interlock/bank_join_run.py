"""Private bounded runs with one saved simulation state per local condition."""
from bank_joint import *
def parse(name,data):
    rows={};seed=None;done=[]
    for line in data.splitlines():
        fields=line.split()
        if fields[0]=="prime":
            seed=list(map(int,fields[1:]));need(seed[1:]==[0x3f800000,1,0x1401],"seed")
        elif fields[0]=="PASS":need(fields[1]==name,"end")
        elif fields[0]=="done":done.append(fields[1])
        else:
            kind,case=fields[:2]
            rows.setdefault(case,{}).setdefault(kind,[]).append(list(map(int,fields[2:])))
    need(done==list(rows) and data.endswith("PASS "+name+"\n") and seed,done)
    need(list(rows)==(["hidden","cell","visible","wrong_bank","neighbor","quiet"] if name=="quick" else [name]),"case count")
    for key,case in rows.items():
        st=case["store"][0];ends=case["finish"][0]
        t,w,c,a,e,tr,cu,off,journal,flow,run=ends
        trial=case["begin"][0]
        need(st[1]==0x3f800000 and journal==0x1401 and not run,key)
        if key=="visible":
            need(a and tr and not e and not c,"visible")
        else:
            rd=case["read"][0]
            need(rd[0]==st[0]+1 and rd[3:]==st[2:4],"timing")
            if key in ("hidden","cell","silent","wrong_bank"):
                need(e==1 and not a and rd[1:3]!=rd[3:5] and tr==(key!="silent"),("read",key))
            elif key=="neighbor":need(a and tr and not e,"neighbor")
            else:need(not a and not e and not tr,key)
        hits=[r[2] for r in case.get("token",[])]
        if key=="quiet":need(hits==[0] and w==c==2492 and not off,"quiet")
        elif key in ("fresh","later","silent"):
            need(hits==list(CARD) and w==c==13*2492 and cu==off==1,"positive")
            need(case["result"]==[[0,1,1,2,0x21402],[1,1,1,0,0x21402],[2,0,0,0,0x1401]],"review")
            need(len(case["review"])==36,"tail")
            need(bool(case.get("alter"))==(key=="later"),"alter")
        else:need(not hits and not off and not cu and tr,"fail closed")
    return dict(seed=seed,rows=rows)
def main(out,quick=False):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="write-confirm-") as temp:
        d=Path(temp);meta=create(d,True)
        print(meta["version"],flush=True)
        results={}
        for group in (["quick"] if quick else ["quick","fresh","silent","later"]):
            print("Starting",group,flush=True)
            with (out/(group+".txt")).open("x") as stream:
                run=sp.run([d/"obj_dir/Vbank_joint",group],cwd=d,stdout=stream,stderr=sp.STDOUT,timeout=158)
            body=(out/(group+".txt")).read_text()
            need(not run.returncode,body[-880:])
            results[group]=parse(group,body)
            for line in body.splitlines():
                if line.startswith("finish "):print(line,flush=True)
        if not quick:
            # Equal candidate trajectories across genuine and spurious origins.
            records=[results[k]["rows"][k] for k in ("fresh","silent","later")]
            for k in ("token","review","result"):
                need(records[0][k]==records[1][k]==records[2][k],k)
        save(out/"record.json",dict(meta=meta,groups=results))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),"--quick" in sys.argv)
