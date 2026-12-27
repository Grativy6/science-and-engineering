"""Replay both mirrors and all original moving-owner examples with the new circuit."""
from paths import lane,sources,old,need,Path,tempfile,sys,json
short=lane.harvest.short
reader,PRIOR=short.reader,short.PRIOR
compose=reader.compose
sys.path.insert(0,str(reader.EARLIER))
import twins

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
        driver.write_text(prefix.split("int main(){")[0]+(PRIOR/"follow.cpp").read_text(encoding="utf8"),encoding="utf8")
        binary=old.build(tmp,32,"first_light",list(map(str,files+[driver])))
        results=json.loads(old.run(tmp,binary,data=stim))
    need(len(results)==5,"samples")
    for v,shape in zip(results,rows):
        v["rows"]=shape
        need(v["ready"]<16384 and len(v["questions"])==8,"timing")
        need(v["questions"][0][6]==257,"first shipment")
    need(all(v["mode"]!=8 and any(q[2] is not None for q in v["questions"]) for v in results[:-1]),"earlier route")
    need(results[-1]["mode"]==8 and all(q[2] is None for q in results[-1]["questions"]),"neighbor")
    print("PASS 5 compact boots, 35 owner moves, 280 comparisons",[(v["key"],v["mode"]) for v in results])
    return results


def check(edges,cuts):
    data=[]
    with tempfile.TemporaryDirectory(prefix="room-twin-") as root:
        for bits in (32,33):
            twins.sources=lambda folder,online,lanes:sources(bits,folder,online)
            data.append(twins.test(Path(root)/str(bits),bits,1,edges))
    return dict(mirrors=data, movement=run(cuts))


if __name__=="__main__":
    result=check(json.loads(Path(sys.argv[1]).read_bytes()),json.loads(Path(sys.argv[2]).read_bytes()))
    if len(sys.argv)==4:
        with open(sys.argv[3],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
