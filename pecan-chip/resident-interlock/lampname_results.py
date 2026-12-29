"""Check the public enrollment, every signature and all clocked receipt decisions."""
from lampname_root import *
from writer_results import get,TOOLS
import lampname_delivery as delivery,lampname_proof as proof
import lampname_keys as keys,lampname_capture as cap
import subprocess as sp,json

def verify(base=ROOT):
    pub,tests=delivery.build(base)
    data=get(base/"delivery/checked.json");files=["lampname.sv","lampname_trial.sv"]
    need(data["inputs"]==({n:sha(HERE/n) for n in files}|{"delivery.txt":digest(delivery.stimuli(tests))}),"consumer pins")
    need(data["public"]==sha(base/"enrollment/public.json"),"paired roster")
    raw=text(base/"delivery/verdicts.txt")
    stats=delivery.evaluate(raw,tests)
    need(stats==data["stats"] and stats["tests"]==1824 and stats["cycles"]==8310,"coverage")
    maps=get(base/"mapped/cost.json")
    need(maps["stats"]==stats and maps["statements"]==sha(base/"pins/origin.txt") and
         maps["receipt"]==digest("\n".join(l for l in raw.splitlines() if l.startswith(("read ","PASS ")))),"gates")
    need([m["constant"] for m in maps["mapped"]]==[["1","0"],["0","1"],[]],"hardwired")
    cost=[m["price"] for m in maps["mapped"]]
    need([c["ff"] for c in cost]==[144,144,145],"storage")
    checks=get(base/"formal/proof.json")
    fs=["gleam_receipt.sv","lampname.sv","lampname_monitor.sv"]
    need(checks["inputs"]=={n:sha(HERE/n) for n in fs} and checks["abc"]==maps["logic"],"proof inputs")
    labels=[f"{f}-{t}" for f,n in proof.TESTS for t in range(n+1)]
    for n,r in zip(labels,checks["checks"],strict=True):
        s=text(base/"formal"/(n+".txt"));need(n==r["name"],n)
        if n.endswith("-0"):need("Property proved" in s and "Status = 1" in s,n)
        else:need("Status = 0" in s and f'asserted in frame {r["frame"]}' in s,n)
    refs=cap.reference(list(previous_run.cases()))
    records={}
    for k,r in tests.items():
        del r["vectors"],r["expect"]
        if k in refs:
            z=refs[k];r["old"]=z["mail"][-1][10]
            r["emitted"]=z["face"];r["driver"]=z["edges"];r["eye"]=z["saw"]
        records[k]=r
    # A matched prior history can produce a validly signed mistaken observation.
    # Preserve the distinction when comparing with the legacy reader.
    for w in (1,2):
        v=records[f"{w}/whole"]
        need(v["old"] and not v["log"][-1][5] and not v["driver"],"old exchange")
        need(not records[f"{w}/reflection"]["emitted"] and records[f"{w}/reflection"]["log"][-1][5],"sensor boundary")
    need(len(pub["receipts"])==966 and len(set(pub["pins"]))==2,"enrollment")
    print("PASS 1,788 original histories, 1,932 module signatures, 2 replacements, 1,824 receipt trials, 8,310 cycles, 2 proofs, 7 witnesses, 3 mappings")
    return dict(pins=pub["pins"],spares=[x[0] for x in pub["replacements"].values()],runs=records,
                prefix=keys.PREFIX.hex(),costs=cost,stats=stats)
def rebuild():
    with tempfile.TemporaryDirectory(prefix="fresh-lamp-") as tmp:
        d=Path(tmp)
        def go(script,folder,limit):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(script+".py"),d/folder],
                   cwd=HERE,check=True,timeout=limit)
        go("lampname_capture","pins",180)
        go("lampname_keys",".",120)
        go("lampname_proof","formal",135)
        for name,part in [("delivery","delivery"),("price","mapped")]:
            code="import lampname_"+name+" as x; p=x.Path("+repr(str(d))+"); x."+("run" if name=="delivery" else "main")+"(p/"+repr(part)+",p)"
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u","-c",code],cwd=HERE,check=True,timeout=295)
        a=verify(d);b=verify()
        need(not set(a["pins"])&set(b["pins"]),"new enrollment")
        need(a["costs"]==b["costs"] and a["stats"]==b["stats"],"physical replay")
        for k,r in a["runs"].items():
            s=b["runs"][k]
            need(r["nonce"]!=s["nonce"] and r["log"]==s["log"],k)
            need([(v.get("reason"),v.get("key")) for v in r["actions"]]==[(v.get("reason"),v.get("key")) for v in s["actions"]],k)
        need(get(d/"formal/proof.json")==get(ROOT/"formal/proof.json"),"symbolic replay")
        print("PASS independent commissioning, fresh challenges, matching decisions and mapped prices")
def page():
    src=text(HERE/"lampname.in");base=text(HERE/"wire.in")
    style=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==src.count("__STYLE__")==1,"page")
    return src.replace("__STYLE__",style).replace("__DATA__",json.dumps(verify(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("lampname_results.py [--all | --write]")
    file=HERE/"Signed-at-the-Lamp.html";html=page()
    if sys.argv[1:]==["--write"]:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    need(text(file)==html,"viewer drift")
    print("PASS",file.name,len(html.encode()),"bytes")
