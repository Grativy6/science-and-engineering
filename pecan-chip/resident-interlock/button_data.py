"""Select a real compiled control for each interactive comparison."""
from review_sources import HERE,BASE,sim,execute,need,sha,tap
from pathlib import Path
import sys,tempfile,shutil,json
COLS=["power","cmd","choice","subject","time","valid","button","seen","ok","owner","policy","withdraw","replace","state","show","confirm","proposal","wr","update","journal","effects","event","draft","durable"]
ALT=[3,1,2,4,5,7,6,7,1,7]
def parse(log,fault,n):
    cases=[dict(steps=[]) for _ in range(n)]
    lines=log.splitlines()
    for line in lines:
        if line.startswith("sample "):
            i,j,k,*r=map(int,line.split()[1:])
            need(fault==i and len(r)==len(COLS) and k==len(cases[j]["steps"]),"bad signal")
            cases[j]["steps"].append(r)
        if line.startswith("case "):
            i,j,count,w,y,ack=map(int,line.split()[1:])
            z=cases[j]["steps"]
            need(len(z)==14 and i==fault,"missing samples")
            need(sum(r[15] for r in z)==count and sum(r[17]*r[23] for r in z)==w and
                 sum(r[20] for r in z)==y and sum(r[7]*r[15] for r in z)==ack,"summary")
            cases[j].update(confirm=count,writes=w,effect=y,ack=ack)
    need(all("ack" in r for r in cases),"case shape")
    return cases
def validate(data):
    need(len(data)==8,"eight controls")
    for cases in data:
        need(len(cases)==130,"history count")
        for t in range(10):
            before=cases[t*13+1]["steps"]
            for j in range(11):
                case=cases[t*13+j+2]
                need(before[:j]==case["steps"][:j],"future vote altered past")
                need(case["confirm"]<=1 and case["writes"]<=1,"count")
                need(case["effect"] in (0,1,4),"unknown route")
                need(all(s[6]==int(k==j) for k,s in enumerate(case["steps"])),"button")
    for k in range(130):
        base=data[0][k]
        if base["effect"]:
            need(base["ack"]==base["effect"]==4 and base["writes"]==base["confirm"]==1,"wrong approval")
        for cases in data[1:]:
            need(all(a[:13]==b[:13] and a[22:]==b[22:] for a,b in zip(base["steps"],cases[k]["steps"])),"different input")
    idx=13+5+2
    vote=data[1][idx]
    need(vote["ack"]==4 and vote["effect"]==1 and not data[0][idx]["confirm"],"guide case")
    need(vote["steps"][2][7]==4 and vote["steps"][3][1]==1 and vote["steps"][4][1]==2,"order")
    need(data[1][8*13+5+2]["effect"]==4 and data[0][8*13+5+2]["effect"]==0,"same-label overwrite")
def choose(data):
    validate(data)
    # First scenario also exposes the no-vote and expired-vote faults.
    out={}
    for scene in range(10):
        for p in range(-2,11):
            i=scene*13+p+2
            fault=ALT[scene]
            if p==-1:fault=7
            elif p==-2:fault=3
            elif scene==0 and p>8:fault=6
            out[f"{scene}/{p}"]=[fault,data[0][i],data[fault][i]]
    return out
def main(out):
    script=(HERE/"review_test.sv").read_text().split("    task automatic scenario")[0]+(HERE/"button_cases.svh").read_text()
    with tempfile.TemporaryDirectory(prefix="button-") as wd:
        d=Path(wd)
        for p in BASE:shutil.copyfile(p,d/p.name)
        (d/"review_test.sv").write_text(script)
        files=tap(d)
        data=[parse(sim(d,files,i),i,130) for i in range(8)]
        choose(data)
        with out.open("x") as w:json.dump(dict(bench=sha(d/"review_test.sv"),data=data),w,separators=(",",":"))
        print("PASS 1040 compiled histories, 14560 sample rows, one-button prefix checks")
if __name__=="__main__":main(Path(sys.argv[1]))
