"""Follow the four late witnesses through the actual encoder, boot and owner moves."""
from reader import sources, HERE, compose, need, Path, tempfile, json, sys

def run(cuts):
    old=compose.old
    rows=[item["rows"] for item in cuts["late"]]
    need(rows[0]==[[1,0,0],[2,3,3]],"first veto")
    # Include one additional possible inventory at the same width and phase.
    rows.append([[1,0,0],[2,1,3]])
    stim="".join(str(len(group))+" "+" ".join(str(x) for row in group for x in row)+"\n" for group in rows)
    with tempfile.TemporaryDirectory(prefix="last-crate-owner-") as wd:
        tmp=Path(wd)
        files=sources(32,tmp/"source") + [old.PREV/f for f in old.EARLIER]
        prefix=(old.PREV/"wake.cpp").read_text(encoding="utf8")
        need(prefix.count("int main(){")==1,"clock driver")
        driver=tmp/"source"/"follow.cpp"
        driver.write_text(prefix.split("int main(){")[0]+(HERE/"follow.cpp").read_text(encoding="utf8"),encoding="utf8")
        binary=old.build(tmp,32,"first_light",list(map(str,files+[driver])))
        results=json.loads(old.run(tmp,binary,data=stim))
    need(len(results)==5,"samples")
    for v,shape in zip(results,rows):
        v["rows"]=shape
        need(v["ready"]==467838 and len(v["questions"])==8,"timing")
        need(v["questions"][0][6]==257,"first shipment")
    need(all(v["mode"]!=8 and any(q[2] is not None for q in v["questions"]) for v in results[:-1]),"earlier route")
    need(results[-1]["mode"]==8 and all(q[2] is None for q in results[-1]["questions"]),"neighbor")
    print("PASS 5 compact boots, 35 owner moves, 280 comparisons",[(v["key"],v["mode"]) for v in results])
    return results

if __name__=="__main__":
    data=run(json.loads(Path(sys.argv[1]).read_bytes()))
    if len(sys.argv)==3:
        with open(sys.argv[2],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
