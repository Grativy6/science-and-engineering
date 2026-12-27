"""Verify the public release or rebuild all of the digital experiments."""
from pathlib import Path
import argparse,json,re,tempfile
from reference import HERE,READS,LABELS,TOOLS,expected,initial,need,TYPES,VALUES

def verify(data):
    s=data["library"];proof=data["proof"];runs=data["live"]
    need(s["values"]==VALUES and s["names"]==LABELS and s["initial"]==initial(),"facts")
    need(s["permitted"]==TYPES and s["tools"]==TOOLS,"policy")
    need(s["reads"]==proof["dependencies"]==list(map(list,READS)),"data flow")
    need([p["top"] for p in proof["checks"]]==["policy_check","check_release","check_release"],"checks")
    need(s["control"]==[58,126,660,24] and s["edits"]==[10240,1280] and s["varied"]==9216,"scope")
    full=[(v+1)|(m<<10) for v,m in zip(VALUES,TYPES)]
    for j,operands in enumerate(READS):
        bits=sum(1<<i for i in operands)
        need(s["pass_table"][j]=="".join("1" if n&bits==bits else "0" for n in range(1024)),"policy truth table")
        need(s["examples"][j]==list(expected(full,j)),"approved result")
    need(len(runs)==3,"trials")
    ask=list(range(1,13))+[0];idle=[13,0]
    for i,r in enumerate(runs):
        need(r["reader"]==(idle if i==1 else ask) and r["actor"]==(idle if i==2 else ask),"replies")
        need(r["mail"]==[19,20,17,19,26,1,101 if i==1 else 102] and r["local"]==[101 if i==2 else 102],"prompts")
        t=r["clocks"][1]+1 if i!=2 else 0
        need(r["events"]==[t,0,0,r["clocks"][0]+1 if i!=1 else 0,0,0,t,0,0],"original gates")
        need(r["pins"]==([t+1,t+4,5,(3<<20)+1,0,(2<<20)+3,0] if t else [0]*7)+[0,1,int(i!=1)],"library release")
    need(runs[0]["pins"][:7]==runs[1]["pins"][:7],"note timing")
    print("PASS six routes, 6144 rights checks, three live trials and the recorded control outcomes",flush=True)

def generate():
    import sweep,proof,model
    with tempfile.TemporaryDirectory(prefix="librarian-") as tmp:policy=proof.run(Path(tmp))
    with tempfile.TemporaryDirectory(prefix="sweep-") as tmp:table=sweep.sweep(Path(tmp))
    data=dict(live=model.clock(),library=table,proof=policy)
    return json.loads(json.dumps(data))

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--clock",action="store_true",help="Run the solver, controller and full paired models on Linux")
    args=cli.parse_args()
    data=json.loads((HERE/"signals.json").read_bytes())
    verify(data)
    page=(HERE/"The-Lending-Library.html").read_text(encoding="utf8")
    need(json.loads(re.search("const runs=(.+?);",page).group(1))==data,"viewer inputs")
    print("PASS offline replay",flush=True)
    if args.clock:
        actual=generate()
        verify(actual)
        need(data==actual,"fresh experiment differs from saved fields")
        print("PASS fresh hardware replays and solver results match")
