"""Parse OpenROAD reports. Time sources, sinks and both edge polarities."""
from pathlib import Path
import json,re,sys
def need(ok,key):
    if not ok:raise ValueError(key)
def rows(text):
    return [(a,b,float(c)) for a,b,c in re.findall(
        r'(?m)^\s*(\S+)\s+\([^\n]*?\)\s+(\S+)\s+\([^\n]*?\)\s+(-?\d+\.\d+)\s*$',text)]
def parse(text,bits,rate):
    clocks={2:"I",4:"IQ",8:"IEQT"}[rate]
    def after(left,right):return text.split(left,1)[1].split(right,1)[0]
    need("PAIR_END" in text and "[ERROR " not in text,"complete report")
    edges=[k+pol for pol in ("rise","fall") for k in clocks]
    banks={k:[int(a),int(b)] for k,a,b in re.findall(r"(?m)^BANK (\w+) (\d+) (\d+)$",text)}
    need(set(banks)==set(clocks) and all(all(x) for x in banks.values()),"bank coverage")
    T={k:float(t) for k,t in re.findall(r"(?m)^([IEQT])\s+([\d.]+)\s+[\d.]+\s+[\d.]+\s*$",after("END_CHECKS","GEOMETRY"))}
    need(set(T)==set(clocks) and len(set(T.values()))==1,"clocks")
    period=T["I"]
    pairs=[]
    for i,k in enumerate(edges):
        for j,l in enumerate(edges):
            block=after("PAIR "+k[0]+" "+k[1:]+" "+l[0]+" "+l[1:]+"\n","PAIR").strip()
            paths=rows(block)
            need(paths,(k,l,block[:144]))
            a,b,s=min(paths,key=lambda x:x[2])
            g=((j-i)%rate or rate)/rate
            pairs.append(dict(launch=k,capture=l,start=a,end=b,slack=s,gap=g,period=period-s/g))
    def value(pol):
        return float(re.search(r"worst slack "+pol+r" +(-?[\d.]+)",after("TOTAL "+pol+"\n","END_TOTAL "+pol))[1])
    worst=max(pairs,key=lambda a:a["period"])
    need(abs(min(x["slack"] for x in pairs)-value("max"))<.001,"pair coverage")
    cells=int(re.search(r"(?m)^CELLS (\d+)",text)[1])
    guard=after("\nGUARD\n","END_GUARD")
    errors=[l.strip() for l in guard.splitlines() if "VIOLATED" in l]
    geom=list(map(int,re.search(r"(?m)^GEOMETRY ([\d ]+)",text)[1].split()))
    require=worst["period"]
    return dict(bits=bits,rate=rate,nominal=period,need=require,limit=1000/require,details=worst,
        min_slack=value("min"),setup=value("max"),electrical=errors,banks=banks,geometry=geom,cells=cells,
        unconstrained=after("\nCHECKS\n","END_CHECKS").strip(),pairs=pairs)
if __name__=="__main__":
    path=Path(sys.argv[1])
    b,r=map(int,path.parent.name.split("-")[0].split("x"))
    z=parse(path.read_text(),b,r)
    print({k:z[k] for k in ("bits","rate","limit","details","min_slack","cells","unconstrained")},len(z["electrical"]))
    if len(sys.argv)==3:Path(sys.argv[2]).write_text(json.dumps(z,indent=1))
