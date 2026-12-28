"""Score, replay and publish only to the offline bench on Linux."""
from pathlib import Path
import sys,json,hashlib,tempfile,subprocess as sp
from writer_root import ROOT,HERE,ASK,emit,sha,need
from writer_run import records,cases,vectors,NAMES,score
from writer_price import signature
from writer_check import TASKS
from writer_isolate import UNWANTED,specialized
from review_results import TOOLS,text,get
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def trimmed(d,files,extra):return [n for n in files if n!="writer_port.sv"]+extra[:3]
def emit_rtl(d):
    # A self-contained local elaboration unit for the intended top.
    d.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp);files=emit(src);extra=specialized(src)
        for name in trimmed(src,files,extra):
            if name not in ("seat_reader.sv","ember_port.sv","hold_still_ember.sv","hold_interlock.sv","hold_roles_tap.sv",
                    "job.sv","question_frame.sv","quiet_job.sv","quiet_review.sv","quiet_port.sv"):continue
            body=text(src/name)
            if name=="job.sv":body=body[:body.index("endmodule")+9]+"\n"
            (d/name).write_bytes(body.encode())
    print("RTL in",d,"- top writer_port with CONTROL=0")
def check(base=ROOT):
    ports=get(base/"paths/results.json");proof=get(base/"proof4/proof.json");size=get(base/"layout/size.json")
    isolation=get(base/"quiet/isolation.json")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);files=emit(d);extra=specialized(d)
        strings={f:digest(text(d/f)) for f in files+extra}
    for z,more in ((ports,["writer_test.sv"]),(proof,["writer_proof.sv"]),(size,[]),(isolation,extra)):
        need(z["inputs"]=={f:strings[f] if f in strings else digest(text(HERE/f)) for f in files+more},"pin drift")
    need(size["abc"]==proof["abc"]==isolation["abc"] and size["library"]==isolation["library"],"mapper")
    items=list(cases())
    need(ports["replies"]==records()[1] and sha(ASK)==ports["detector"] and ports["vectors"]==digest(vectors(items)),"fixtures")
    cases_out={}
    for i,name in enumerate(NAMES):
        actual=score(text(base/"paths"/(name+".txt")),i,items)
        need(actual==ports["tests"][name],name)
        cases_out[name]=actual
    def starts(n,k):return cases_out[n]["by_kind"][str(k)]["starts"]
    need(starts("resident",0)==164 and not starts("resident",1),"panels")
    need(starts("splice",4)==26 and starts("resident",4)==0,"helper")
    need(starts("resident",6)==0 and starts("leak",6)==26 and starts("resident",19)==26 and starts("leak",19)==0,"reload")
    need(cases_out["late"]["counts"]["wrong_address"]==2,"destination")
    need(cases_out["leak"]["counts"]==cases_out["resident"]["counts"],"count cancellation")
    for item,(mode,t,prove) in zip(proof["checks"],TASKS,strict=True):
        name=f"port{mode}-t{t}";need(item["name"]==name,name)
        log=text(base/"proof4"/(name+".txt"))
        if prove:need("Property proved" in log and "Status = 1" in log and item["frame"] is None,name)
        else:need(f"asserted in frame {item['frame']}" in log and "Status = 0" in log,name)
    log=text(base/"quiet/equivalence.txt");need("Property proved" in log and "Status = 1" in log,"clean variant")
    for rows,clean in ((size["rows"],False),(isolation["rows"],True)):
        need(len(rows)==(2 if clean else 6),"maps")
        for z in rows:
            if z["top"]=="question_frame":need(z["cost"]["ff"]==5,"parser");continue
            need(z["cost"]["ff"]==59,"storage")
            idx=z["mode"]
            need(z["transcript"]==signature(text(base/"paths"/(NAMES[idx]+".txt"))),"netlist")
            need(all(z["fanout"][n]==["draft"] for n in ["helper","draft_a","draft_b"]),"draft")
            need(("effects" in z["fanout"]["helper_piece"])==(idx==1),"helper path")
            need(not set(UNWANTED).intersection(z["connections"]["resets"]) if clean else
                 all(x in z["connections"]["resets"] for x in ("turn","set_map","button","journal","token_valid","halted","trap")),"async")
    print("PASS 278 source streams per recipient and grant setting, 4 x 1,474 runs, 296 detailed trajectories")
    print("PASS 3 sampled proofs, 5 witnesses, 6 mapped replays and reset/fanout separation")
    return dict(cases={name:z["traces"] for name,z in cases_out.items()},size=[r["cost"] for r in isolation["rows"]])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="resident-fresh-") as wd:
        d=Path(wd)
        for prog,folder in (("writer_run","paths"),("writer_check","proof4"),("writer_price","layout"),("writer_isolate","quiet")):
            args=[d/"paths"] if folder in ("layout","quiet") else []
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(prog+".py"),d/folder,*args],cwd=HERE,timeout=180,check=True)
        need(check(d)==check(),"replay mismatch")
        for name in ("paths/results.json","proof4/proof.json","layout/size.json","quiet/isolation.json"):
            need(get(d/name)==get(ROOT/name),name)
        emit_rtl(d/"rtl")
        sp.run([sys.executable,"-B",TOOLS,"iverilog","-g2012","-s","writer_port","-o",d/"gate",*(d/"rtl").glob("*.sv")],cwd=HERE,timeout=35,check=True)
        print("PASS cold rebuild, AIGs, netlist comparisons and exported RTL elaboration")
def page():
    src=text(HERE/"writer.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--rtl":emit_rtl(Path(sys.argv[2]));sys.exit(0)
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("writer_results.py [--all | --write | --rtl FRESH_DIRECTORY]")
    html=page();f=HERE/"One-Borrowed-Piece.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
