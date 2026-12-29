"""Verify original signatures and owner journal, then compare transition and gate results."""
from socketlab_hardware import main as hardware,COMPARE
from socketlab_run import *
from writer_results import TOOLS
import subprocess as sp

def switches(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="switches-") as tmp:
        d=Path(tmp);files=["socketlab.sv","socketlab_cmos.sv"]
        for f in files:(d/f).write_bytes((HERE/f).read_bytes())
        execute(d,"iverilog","-g2012","-s","socket_switches","-o","sim",*files)
        raw=execute(d,"vvp","sim")
        (out/"levels.txt").write_text(raw)
        save(out/"proof.json",dict(input=pins(d,files),trace=digest(raw)))
def verify(base=ROOT):
    d=prove(base/"ledger");tests,vec=schedule(d)
    primary=base/"rtl";gates=base/"gates";sw=base/"switches"
    raw=text(primary/"output.txt");doc=read(primary/"counts.json")
    stats=score(raw,tests);sv=["lampname.sv","socketlab.sv","socketlab_trial.sv"]
    need(doc["inputs"]==({n:sha(HERE/n) for n in sv}|{"cases.txt":digest(vec)}) and
         doc["trace"]==digest(raw) and doc["stats"]==stats,"RTL")
    g=read(gates/"hardware.json")
    need(g["inputs"]==doc["inputs"]|{"truth.sv":digest(COMPARE),"socketlab_monitor.sv":sha(HERE/"socketlab_monitor.sv")} and
         g["stats"]==stats,"mapping")
    need(len(g["proof"])==7,"proofs")
    for t,test in enumerate(g["proof"]):
        proof=text(gates/f"rule-{t}.txt")
        if t:need(f'asserted in frame {test["frame"]}' in proof and "Status = 0" in proof,t)
        else:need("Property proved" in proof and "Status = 1" in proof,"safety")
    table=text(gates/"table.txt");need(digest(table)==g["table"],"truth")
    s=read(sw/"proof.json");raw=text(sw/"levels.txt")
    need(s["input"]=={n:sha(HERE/n) for n in ("socketlab.sv","socketlab_cmos.sv")} and
         s["trace"]==digest(raw),"switches")
    levels=[]
    for n,(ref,obs) in enumerate(zip(table.splitlines(),raw.splitlines(),strict=True)):
        _,p,rtl,lib=ref.split();_,q,states=obs.split()
        z,a,b=map(int,p);inv=1-z;left=1-a*inv;right=1-b*z
        need(int(q,2)==n and p==q and rtl==lib==states[-1] and
             list(map(int,states))==[inv,left,right,1-left*right],("levels",n))
        levels.append(states)
    need(len(levels)==8,"all input words")
    d["levels"]=levels;d["stats"]=stats
    d["cost"]={k:{i:v[i] for i in ("total","ff","area","cells")} for k,v in g["cost"].items()}
    d["trace"]={k:v for k,v in tests.items() if not k.startswith("boundary")}
    print("PASS 1932 earlier reports, 28 events, 17 live receipts, 8 change controls,",
          stats,"one induction, six witnesses, all eight switch and cell cases")
    return d
def rebuild():
    with tempfile.TemporaryDirectory(prefix="fresh-socket-") as tmp:
        d=Path(tmp)
        for part in ("history","rtl","gates","switches"):
            cmd="from socketlab_results import *; d=Path("+repr(str(d))+"); "+{
              "history":'(d/"ledger").mkdir(); capture(d/"ledger"); publish(d/"ledger")',
              "rtl":'run(d/"rtl",d)',"gates":'hardware(d/"gates",d)',
              "switches":'switches(d/"switches")'}[part]
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u","-c",cmd],cwd=HERE,check=True,timeout=240)
        fresh=verify(d);original=verify()
        for k in ("prior","cost","levels","stats","trace","checks"):
            need(fresh[k]==original[k],("compare",k))
        need(fresh["anchor"]["owner"]!=original["anchor"]["owner"],"new owner")
        for a,b in zip(fresh["turns"],original["turns"],strict=True):
            need(a["pins"]!=b["pins"] and a["nonce"]!=b["nonce"] and a["status"]==b["status"],"replay")
        print("PASS fresh keys and challenges, identical earlier archive, outcomes and mapped traces")
def page():
    src=text(HERE/"socketlab.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"page")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("socketlab_results.py [--all | --write]")
    file=HERE/"Same-Socket.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
