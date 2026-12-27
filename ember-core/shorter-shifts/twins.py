"""Two equal footprints can demand different answers. Read both on the real bench."""
from compose import LAB, TARGETS, old, sources
import json, sys, tempfile
from pathlib import Path


def test(tmp, bits, n, edges):
    tmp.mkdir()
    driver = (old.PREV/"wake.cpp").read_text(encoding="utf8")
    # Fix the first question to spare places. Retain all seven answer and veto checks.
    driver = old.patch(driver, "int q=2;", "int q=3;")
    driver = old.patch(driver, "for(int j=0;j<7;j++)if(r.ask(j)!=HOLD){q=j;break;}", "")
    files = sources(tmp/"src", True, n) + [old.PREV/f for f in old.EARLIER]
    probe = tmp/"src"/"pair.cpp"
    probe.write_text(driver,encoding="utf8")
    unit = old.build(tmp,bits,"first_light",list(map(str,files+[probe])))
    t = next(e["trials"] for e in edges if e["bits"] == bits)
    ids = {v["test"]:v["id"] for v in t}
    # For m=2, L=4, w=2, phases 0 and 2 both have 3 owners and stride 254.
    extent = 3*254
    last_left = ids["pair left final"]
    last_right = ids["pair right first"] + extent - 1
    old.need(last_right-last_left == extent, "neighbor")
    rows = [json.loads(x) for x in old.run(tmp,unit,data=f"{last_left}\n{last_right}\n").splitlines()]
    old.need([v["id"] for v in rows]==[last_left,last_right], "word order")
    old.need(all(v["mode"]==5 and v["job"]==3 and v["capacity"]==4 for v in rows), "mode")
    old.need(all(rows[0][f]==rows[1][f] for f in ("match","armed","reply")), "same packet")
    old.need([v["stock"] for v in rows]==[253,255] and [v["result"] for v in rows]==[65535,1], "contrast")
    print("PASS",bits,"same extent, match and reply edges, different owners and replies",rows,flush=True)
    return dict(bits=bits, lanes=n, length=extent, observed=rows)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="fold-twins-") as wd:
        edges = json.loads(Path(sys.argv[1]).read_bytes())
        data = [test(Path(wd)/str(b),b,n,edges) for b,n in TARGETS]
    if len(sys.argv)==3:
        with open(sys.argv[2],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
