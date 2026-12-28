"""Verify stored pair checks, generate the public viewer and optionally rebuild."""
from pair_build import prepare,main_source,ROOT,OLD,HERE,need,sha
from pair_run import GROUPS,parse
from review_results import text,get,TOOLS
from bank_results import normalized
from writer_results import digest
from pathlib import Path
import tempfile,subprocess as sp,json,sys
import pair_induct
def check(base=ROOT):
    record=get(base/"engine/run.json");proof=get(base/"induct/proof.json");cost=get(base/"size.json")
    rec={}
    for n,groups in enumerate(GROUPS):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);files=prepare(d,n)
            pins={v:normalized(d/v) for v in files}
            src=main_source()
            for owner,name in (("mem","hidden"),("mem","cells"),("evidence","marks")):
                src=src.replace("MEM_"+name.upper(),"bank_joint__DOT__engine__DOT__"+owner+"__DOT__"+name)
            pins["trial.cpp"]=digest(src)
            need(pins==record["builds"][n]["inputs"],"changed source")
        for key in groups:
            rec.update(parse(key,text(base/"engine"/(key+".txt"))))
    need(record["results"]==rec,"traces")
    old=get(OLD/"joined/record.json")["groups"]
    for k in ("fresh","even","mixed","joint"):
        for field in ("token","review","result"):
            need(rec[k][field]==old["fresh"]["rows"]["fresh"][field],"changed pin record")
    need(rec["old"]["token"]==old["quick"]["rows"]["quiet"]["token"],"old state")
    for a,b in (("two","half_even"),("mixed","separate_old"),("two_words","separate")):
        need(rec[a]["begin"]==rec[b]["begin"] and rec[a]["flip"][0][1:3]==rec[b]["flip"][0][1:3],"pair setup")
    with tempfile.TemporaryDirectory() as wd:
        d=Path(wd);names=pair_induct.assemble(d)
        need(proof["inputs"]=={n:normalized(d/n) for n in names},"proof inputs")
    need(proof["inputs"]["paired.sv"]==normalized(base/"induct/paired.sv"),"saved proof source")
    for key in ("reset","step","code0","code1","mismatched","missed","nomask"):
        data=text(base/"induct"/(key+".txt"))
        good=key in ("reset","step","code0","code1")
        need(("no model found: SUCCESS!" if good else "model found: FAIL!") in data,key)
    for n,pin in cost["inputs"].items():need(pin==sha(HERE/n),n)
    need(len(cost["blocks"])==6,"costs")
    for i,r in enumerate(cost["blocks"]):
        need((r["order"],r["bits"],r["side_bits"])==(i>=3,i%3,(i%3)*4984),"width")
    print("PASS 14 connected conditions, real sampled tokens and owner records, 3 matched check-width pairs")
    print("PASS full-size read/mark induction, 2 error-law proofs, 3 expected violations, 6 mappings")
    return dict(records=rec,cost=[[x["cells"],x["area"]] for x in cost["blocks"]])
def rebuild():
    with tempfile.TemporaryDirectory(prefix="pair-replay-") as wd:
        root=Path(wd)
        for name,folder,limit in (("pair_induct","induct",175),("pair_cost","size.json",78),("pair_run","engine",800)):
            sp.run([sys.executable,"-B",TOOLS,sys.executable,"-B","-u",HERE/(name+".py"),root/folder],
                   cwd=HERE,check=True,timeout=limit)
        need(check(root)==check(),"reproduction")
        for n in ("induct/proof.json","size.json","engine/run.json"):
            need(get(root/n)==get(ROOT/n),n)
        print("PASS freshly compiled single- and two-bit runs, proof and mapping records")
def page():
    src=text(HERE/"pair.in");base=text(HERE/"wire.in")
    block=base[base.index("<style>"):base.index("</style>")+8]
    need(src.count("__DATA__")==1,"template")
    return src.replace("__STYLE__",block).replace("__DATA__",json.dumps(check(),separators=(",",":")))
if __name__=="__main__":
    if sys.argv[1:]==["--all"]:rebuild()
    elif sys.argv[1:] not in ([],["--write"]):raise SystemExit("pair_results.py [--all | --write]")
    html=page();f=HERE/"The-Next-Read.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(f)==html,"page drift")
    print("PASS",f.name,len(html.encode()),"bytes")
