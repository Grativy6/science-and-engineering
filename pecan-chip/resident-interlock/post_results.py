"""Audit the two-turn bench and bind its private offline comparison to actual pins."""
from post_root import HERE,ROOT,CONFIG,need,sha,text
from writer_results import get,TOOLS,digest
from post_cases import vectors,bench,experiments
from post_run import parse,controls
from post_price import lower,wrappers,normalization,clear_probes
from post_check import sources,tasks
from post_bound import program
import post_live,json,tempfile,sys,subprocess as sp
from pathlib import Path
GUIDE={
 "yes":"reference","never":"event","other":"actor","quote":"actor","combined":"scope","helper":"borrow","helper_post":"reported",
 "early":"catchup","on_edge":"catchup","during":"catchup","late":"catchup","stuck":"held","new_post":"held","twice":"reference",
 "pulse":"sampled","other_pulse":"sampled","same_edge":"event","fresh":"reference",
 "held_reboot":"key","reload":"event","cut":"event","old_end":"reference","new_load":"reference",
 "quiet":"event","no_press":"reference","bad_display":"reference","last":"reference","after":"reference",
 "reset_before":"reference","cut_after":"reference","after_paid":"reference","pulse_after":"sampled","conflict":"event"}
def read_pins(d,files):
    return {n:digest(text(d/n)) for n in files}
def check(base=ROOT):
    p=get(base/"proof2/proof.json");t=get(base/"turns/trials.json");c=get(base/"mapped/size.json")
    live=get(base/"live/result.json");cert=get(base/"witness/certificate.json")
    items=experiments();all_tests={}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);f=sources(d)
        need(p["inputs"]==read_pins(d,f),"proof pins")
        need(text(base/"proof2/integrated.sv")==text(d/"paired.sv"),"proof source")
        need(t["inputs"]==dict(read_pins(d,f[:-2]),**{"bench.sv":digest(bench()),"drive.txt":digest(vectors(items))}),"trial sources")
        wrappers(d);need(c["inputs"]==read_pins(d,f[:-2]+["measured.sv"]),"price inputs")
        need(c["abc"]==p["abc"],"solver")
        need(digest(program())==cert["walk"] and cert["timer"]==sha(HERE/"post.sv"),"walk")
        x=d/"joint";x.mkdir()
        names=post_live.sources(x)
        need(live["inputs"]==read_pins(x,names+["compare.cpp"]),"live build")
    for item,(top,m,timing,pass_needed) in zip(p["checks"],tasks(),strict=True):
        key=f"{top}-{m}-{timing}"
        log=text(base/"proof2"/(key+".txt"));need(item["name"]==key,key)
        if pass_needed:need("Status = 1" in log and "Property proved" in log and item["frame"] is None,key)
        else:need("Status = 0" in log and f"asserted in frame {item['frame']}" in log,key)
    need(len(items)==t["cases"]==3496,"coverage")
    for name in CONFIG:
        z=parse(text(base/"turns"/(name+".txt")),name,items)
        need(t["totals"][name]==dict(counts=z["counts"],groups=z["groups"]),name)
        all_tests[name]=z
    need(t["witnesses"]==controls(all_tests),"weak controls")
    trials=all_tests["shared"]
    need(trials["counts"]["extra"]==trials["counts"]["lost"]==0 and trials["counts"]["effects"]==348,"contract")
    need(all_tests["sampled"]["counts"]["extra"]==10,"pulses")
    need(c["bound"]==lower()==cert["bound"],"bound")
    witness=text(base/"witness/witnesses.txt")
    need("PASS 28 pairs 16" in witness and witness.count("pair ")==28 and witness.count("cut ")==16,"reachability")
    seen=set();summaries={};gates=0
    for row in c["rows"]:
        top,name,rev=row["top"],row["name"],row["reversed"]
        k=top+name+str(int(rev));need(k not in seen,k);seen.add(k)
        need(row["ff"]=={"shared":4,"reference":5,"sampled":3}[name]+(0 if top=="post_timer" else 59),k)
        if top!="post_timer":
            need(all(not row["fanout"][o] for o in ("report","reported_notice","back","helper_piece")) and
                row["fanout"]["helper"]==["draft"] and "deny" in row["controls"]["resets"],"fanout")
        if "transcript" in row:
            source=normalization(text(base/"turns"/(name+".txt")))
            if top=="post_core":source=clear_probes(source)
            need(row["transcript"]==digest(source),k);gates+=1
        summaries.setdefault(top+name,[]).append([row["ff"],row["cells"],row["area"]])
    need(len(seen)==18 and gates==6,"cost matrix")
    rows=post_live.parse(text(base/"live/pins.txt"))
    need(rows==live["record"] and rows["match"]==[[65308244,1,1,1,0]],"joined decisions")
    for n in range(3):
        branch=[a[1:] for a in rows["decision"] if a[0]==n]
        expected=rows["result"][n]
        need(len(branch)==12 and [sum(r[j] for r in branch) for j in (4,5,6)]==expected[1:4],"review totals")
        for j,button,stop,card,press,write,start,grant,*right in branch:
            need(button==int(j==2 and n!=2) and stop==int(n==1 and j==4),"button")
            need(not press or (button and card==2 and grant==0x1401),"vote")
            need(not start or (j==5 and grant==0x21402 and n==0),"release")
    selected={}
    keys={f"{name}/{w}":stim[1:] for name,w,stim,_,keep in items if keep}
    for name,mode in GUIDE.items():
        for w in (1,2):
            k=f"{name}/{w}";left=trials["cases"][k];right=all_tests[mode]["cases"][k]
            trace=[]
            for j,((label,step),a,b) in enumerate(zip(keys[k],left["pins"],right["pins"],strict=True)):
                if label in ("load","finish","settle","isolate","bind","release","rest","drain","prepare","offer","piece") and not any(step.get(f) for f in ("pulse","deny","notice")):continue
                trace.append([label,step.get("arm_key",0),step.get("notice",0),step.get("deny",0)|step.get("pulse",0),
                    a["situation"],b["situation"],a["match_card"],a["submit_cue"],b["submit_cue"],
                    a["confirm"],b["confirm"],a["effects"],b["effects"]])
            selected[k]=dict(mode=mode,left=left["result"],right=right["result"],trace=trace)
    print("PASS 11 x 3,496 schedules, 4 symbolic invariants, 12 witnesses, 28 state pairs, 16 interruptions")
    print("PASS 18 mappings and 6 gate simulations, private diagnostic frame and 3 paired reviews")
    return dict(scenarios=selected,live=rows,prices=summaries)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="post-cold-") as td:
        d=Path(td)
        for script,where,limit in (("post_check","proof2",247),("post_run","turns",208),("post_bound","witness",40),("post_price","mapped",208),("post_live","live",312)):
            extra=[d/"turns"] if script=="post_price" else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/where,*extra],
                cwd=HERE,timeout=limit,check=True)
        need(check(d)==check(),"viewer")
        for path in ("proof2/proof.json","turns/trials.json","witness/certificate.json","mapped/size.json","live/result.json"):
            need(get(ROOT/path)==get(d/path),path)
        print("PASS fresh proofs, submissions, grant words, mappings and full clocked comparison")
def page():
    s=text(HERE/"post.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    import re
    need(s.count("__DATA__")==1,"template")
    labels=set(re.findall(r'(\w+):"',s.split("const labels={")[1].split("};")[0]))
    need(labels==set(GUIDE),"scenario names")
    return s.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("post_results.py [--all | --write]")
    html=page();f=HERE/"When-the-Post-Comes.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
