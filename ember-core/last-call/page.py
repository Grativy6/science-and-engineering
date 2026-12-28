"""Verify recorded reader outcomes, the two-step proof controls and timing probes."""
from pathlib import Path
import sys,re,json,hashlib
HOME=Path(__file__).resolve().parent
REC=HOME/"evidence"
KINDS="permission renew swap audience rewrite owner history".split()

def need(p,msg):
    if not p:raise ValueError(msg)

def read(path):return path.read_text(encoding="utf8")
def load(path):return json.loads(read(path))
def digest(path):return hashlib.sha256(read(path).encode("utf8")).hexdigest()
def captures(base,bits,guarded,final):
    stem=str(base/(f"{bits}-"+("protected" if guarded else "original")))
    pins=load(Path(stem+".json"))
    for name in ["bench.cpp"]+["last_call.sv"]*guarded:
        need(pins[name]==digest(HOME/name),name)
    cases={};sweeps={};expected=59+bits-32
    lines=read(Path(stem+".txt")).splitlines()
    need(lines[0]==f"fixtures {expected}","fixtures")
    for line in lines[1:-1]:
        tag,key,*v=line.split()
        if tag=="sweep":
            a,=v
            need(key not in sweeps and len(a)==final+1,"sweep length")
            target="".join("0" if guarded or (i>=final-14 and i%2==0) else "1" for i in range(final+1))
            need(a==target,(stem,key))
            sweeps[key]=a
        else:
            need(tag=="case",line)
            e,got=map(int,v)
            cases.setdefault((key,e),[]).append(got)
    need(sorted(sweeps)==sorted(KINDS if guarded else ["permission"]),"missing sweep")
    tail,n,t=lines[-1].split()
    need(tail=="total" and int(n)==expected+sum(map(len,cases.values()))+sum(map(len,sweeps.values())),"trial count")
    need(int(t)==int(n)*(final+5)+(44 if guarded else 0),"clock count")
    def one(k,e):v,=cases[k,e];return v
    for kind,at,y in [("permission",final,-1),("permission",final-1,-1 if guarded else 2),
        ("permission",2,-1 if guarded else 2),("renew",final,-1 if guarded else 2),
        ("history",final,-1 if guarded else 2),("swap",final-1,-1 if guarded else 2),("wrong_code",-9,-1),
        ("gap",final,2),("reported",final,-1 if guarded else 2),("permission",final+1,2),("renew",final+1,2)]:
        need(set(cases[kind,at])=={y},kind)
    need(cases["unchanged",-9][0]==cases["unchanged",-9][-1]==2,"bookends")
    if guarded:
        for k in ("owner history renew swap audience rewrite binding stop saved capacity duplicate".split()):
            for e in (2,final-19,final-16,final-14,final-2,final-1,final):
                need(set(cases[k,e])=={-1},(k,e))
        for e in (1,final-17,final-1,final):need(one("reset",e)==-1,"reset")
        need(one("expired",-9)==one("no_issue",-9)==one("duplicate",1)==-1,"issue")
        need(one("repeat",-9)==2 and 65535 in cases["unchanged",-9],"one read and policy holds")
    return dict(raw=sweeps["permission"],gap=one("gap",final),reported=one("reported",final),
        after=one("permission",final+1),renew=cases["renew",final][0],clean=cases["unchanged",-9][0],
        trials=int(n),edges=int(t),swept=sum(map(len,sweeps.values())))

def collect(root=REC):
    rows=[]
    for bits,last in ((32,865),(33,852)):
        last_edge=2*(last-1)
        a,b=[captures(root/"sweep",bits,g,last_edge) for g in (0,1)]
        fixtures=(HOME/f"{bits}.txt").read_text().splitlines()
        rec=load(HOME.parent/"pocket-guide/results.json")
        ix=bits-32
        expected=[(v["id"],v["job"],v["result"]) for v in rec["timing"][ix]["trials"]]
        expected.extend((v["id"],0,65535) for s in rec["triples"][ix] for v in s["examples"])
        need(expected==[tuple(map(int,l.split())) for l in fixtures],"fixture drift")
        for name in ("actual","late","duplicate"):
            report=read(root/"proof"/f"{last}-{name}.txt")
            need(("no model found: SUCCESS!" if name=="actual" else "model found: FAIL!") in report,"obligation "+name)
        area=load(root/"proof"/f"{last}-area.json")
        need(area["ff"]==19 and sum(area["types"].values())==area["cells"],"mapping")
        d=root/"rise"/str(last); sta=load(d/"results.json")
        net=read(d/"mapped.v")
        need(re.search(r"DFFR_X1\s+"+sta["pin"]+r"\s+\([^;]*?\.Q\(visible\)",net),"sink")
        for key in ("late","miss","pass","early"):
            x=sta[key];text=read(d/(key+".rpt"))
            need("Error" not in text and "Startpoint: current_veto " in text and "Endpoint: "+sta["pin"]+" " in text,"timing path")
            need(float(re.search(r"(-?[\d.]+)\s+slack \(",text)[1])==x["slack_ns"],key)
            need((x["slack_ns"]>0)==(key in ("early","pass")) and x["min_ns"]>=0,"timing controls")
            need(abs(x["lead_ns"]-x["slack_ns"]-sta["lead_ns"])<.00002,"boundary")
        rows.append(dict(bits=bits,reply=last,first=a,guard=b,lead=sta["lead_ns"]*1000,cells=area["cells"],count=len(fixtures)))
    need(sum(u["guard"]["swept"] for u in rows)==24024,"coverage")
    return rows

def render(rows):
    s=read(HOME/"player.html.in")
    need(s.count("__RUNS__")==1,"data")
    return s.replace("__RUNS__",json.dumps(rows,separators=(",",":")))
if __name__=="__main__":
    rows=collect()
    for u in rows:
        print(u["bits"],"answer edge",u["reply"],"protected",u["guard"]["swept"],"baseline raw losses caught",u["first"]["raw"].count("0"),"of",len(u["first"]["raw"]))
    print("PASS",sum(u[k]["trials"] for u in rows for k in ("first","guard")),"full-reader trials,",sum(u[k]["edges"] for u in rows for k in ("first","guard")),"driven half-edges excluding reset priming")
    text=render(rows);f=HOME/"Last-Call.html"
    if "--write" in sys.argv:
        with f.open("x",encoding="utf8",newline="\n") as fp:fp.write(text)
    else:need(read(f)==text,"viewer drift")
    print("PASS",f.name,len(text.encode("utf8")),"bytes")
