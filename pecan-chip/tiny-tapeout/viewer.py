"""Build the offline pin-and-layout viewer from placement, routed geometry and gate records."""
from pathlib import Path
import json,gzip,hashlib,sys
LAB=Path(__file__).resolve().parent
HERE=LAB/"records"
def get(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def measured(name):
    d=HERE/name
    r=get(d/"metrics.json");target=LAB/"layouts"/r["tile"]
    for k,pin in get(d/"pins.json").items():
        p=d/k if (d/k).exists() else target/k
        assert sha(p)==pin,p
    r.update(json.loads(gzip.decompress((d/"view.json.gz").read_bytes())))
    assert r["drc"][-1]==0 and r["setup"]>=0 and r["hold"]>=0 and len(r["pads"])==43
    assert len(r["coords"])==sum(r["counts"].values())
    return r
def bound():
    if not __debug__:raise RuntimeError("Run with Python checks enabled")
    designs=[measured(n) for n in ("first","second","eco3")]
    station=get(HERE/"stationcheck/report.json")
    assert len(get(HERE/"stationcheck/cases.json"))==12
    assert len({q["digest"] for q in station.values()})==1
    for n,f in [("rtl","eco3/project.sv"),("eco3","eco3/final.v"),("cells","stationcheck/mapped.v")]:
        assert hashlib.sha256(gzip.decompress((HERE/(f+".gz")).read_bytes())).hexdigest()==station[n]["net"]
        assert station[n]["responses"]==504
        assert b"PASS 13701" in gzip.decompress((HERE/"stationcheck"/(n+".log.gz")).read_bytes())
    p=HERE/"replay";r=get(p/"report.json")
    assert r["cases"]==684 and len({q["hash"] for q in r["runs"].values()})==1
    for d,n in zip(("first","second"),("layout","larger")):
        assert hashlib.sha256(gzip.decompress((HERE/d/"final.v.gz").read_bytes())).hexdigest()==r["runs"][n]["netlist"]
    assert sha(LAB/"test/stimulus.txt")==r["stimulus"] and sha(LAB/"test/tile_tb.sv")==r["test"]
    assert sha(LAB/"src/project.sv")==r["runs"]["source"]["netlist"]
    assert gzip.decompress((HERE/"first/project.sv.gz").read_bytes())==(LAB/"src/project.sv").read_bytes()
    assert all(q["result"]=="PASS 36666 cycles 5856 full-byte checks" for q in r["runs"].values())
    formal=gzip.decompress((p/"proof.log.gz").read_bytes()).decode()
    assert "no model found: SUCCESS!" in formal and formal.count("SAT solving finished - model found:")==2
    examples=get(p/"examples.json");assert len(examples["bits"])==128
    for i,(word,*vals) in enumerate(examples["bits"]):
        assert (int(examples["turn"],16)^int(word,16))==(1<<i) and vals==[68,69,53,15]
    area={row["top"]:row["area"] for row in get(HERE/"areas.json")}
    area.update({key:v["area"] for key,v in get(HERE/"variants.json").items()})
    area.update(station=get(HERE/"station.json")["area"],bank=get(HERE/"bank.json")["area"])
    sizes={}
    for line in (HERE/"inputs/tile_sizes.yaml").read_text().splitlines():
        key,_,_,x,y=line.replace('"','').split()
        if key[:-1] in ("1x1","1x2","2x2","3x2","3x4","4x2","8x4"):
            sizes[key[:-1]]=round((round(float(x)/0.46)-12)*(round(float(y)/2.72)-2)*.46*2.72,5)
    for d in designs:assert sizes[d["tile"]]==d["core"]
    print("PASS three layout manifests, SKY130 area, serial comparison, 128 changes, 36,666 pin cycles and 13,701 station cycles")
    return dict(designs=designs,areas=area,sizes=sizes,examples=examples)
def page():
    s=(LAB/"tile.in").read_text(encoding="utf8")
    assert s.count("__DATA__")==1
    return s.replace("__DATA__",json.dumps(bound(),separators=(",",":")))
if __name__=="__main__":
    p=LAB/"One-Tile.html";s=page().encode()
    if sys.argv[1:]==["--write"]:
        with p.open("xb") as h:h.write(s)
    assert p.read_bytes()==s
    print("PASS",p.name,len(s),"bytes")
