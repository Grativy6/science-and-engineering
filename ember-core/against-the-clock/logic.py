"""Independent two-state, zero-delay playback of Yosys's mapped Verilog subset."""
from pathlib import Path
import sys,re,json,struct,tempfile,subprocess as sp,os
HERE=Path(__file__).resolve().parent
REC=HERE.parent/"quarter-turn"
def need(ok,x):
    if not ok:raise ValueError(x)

def replay(root,bits,rate):
    d=root/f"{bits}x{rate}-plain"
    net=(d/"margin.v").read_text()
    lib=(root/"cells.lib").read_text()
    funcs={}
    for name,body in re.findall(r'^  cell \((\w+)\) \{(.*?)(?=^  cell |\Z)',lib,re.M|re.S):
        if name.startswith("DFF"):continue
        terms=re.findall(r'\bfunction\s*:\s*"([^"]+)"',body)
        if len(terms)==1:funcs[name]=terms[0]
    alias={"decoded":"accepted","failed":"refused"}
    for k,v in alias.items():need("assign "+k+" = "+v+";" in net,k)
    ids={"1'b0":0,"1'b1":1}
    def ix(n):
        n=n.strip()
        n=alias.get(n,n)
        return ids.setdefault(n,len(ids))
    def port(n,k=1):
        return [ix(n if k==1 else f"{n}[{i}]") for i in range(k)]
    inp={k:port(k,int(n)+1 if n else 1) for n,k in re.findall(r'(?m)^  input (?:\[(\d+):0\] )?(\w+);',net) }
    out={k:port(k,n) for k,n in [('armed',1),('decoded',1),('failed',1),('held',1),('visible',1),('write_enable',1),('word',16),('private_capacity',3),('private_count',8)]}
    cases=json.loads((REC/"results.json").read_text())["bench"]
    doc=next(x for x in cases if x["bits"]==bits and x["rate"]==rate)
    old=HERE.parent/"pocket-guide"
    jobs=json.loads((old/"results.json").read_bytes())["timing"][bits-32]["trials"]
    triples=json.loads((old/"results.json").read_bytes())["triples"][bits-32]
    checks=[(j["id"],j["stock"],j["capacity"],j["job"],j["result"]) for j in jobs]
    checks+=[(r["id"],r["stock"],r["k"],0,65535) for path in triples for r in path["examples"]]
    need([(k,res) for k,n,c,j,res in checks]==[(row[0],row[-1]) for row in doc['samples']],"fixtures")
    def field(t):
        return ' '.join(str(x) for x in t)
    with tempfile.TemporaryDirectory(prefix="boolean-") as wd:
        p=Path(wd)
        gates=0;flops=0;switches={}
        pack=struct.Struct("<8I").pack
        with (p/"model").open("wb") as f:
            for m in re.finditer(r"(?m)^  (\w+_X\d+) (\w+) \(([^;]+)\);",net):
                kind=m[1]
                con={pin:ix(val) for pin,val in re.findall(r"\.(\w+)\(([^)]+)\)",m[3])}
                if kind.startswith("DFF"):
                    need(kind in ("DFF_X1","DFFR_X1","DFFS_X1"),kind)
                    f.write(pack(0,con["Q"],con["QN"],con["D"],con["CK"],con.get("RN",1),con.get("SN",1),0))
                    flops+=1
                else:
                    y=con.pop("Z" if "Z" in con else "ZN")
                    formula=funcs[kind].replace("!","~")
                    need(re.fullmatch(r"[A-Z0-9~|&^ ()]+",formula),kind)
                    names=sorted(set(re.findall(r"\b[A-Z][A-Z0-9]*\b",formula)))
                    need(set(con)==set(names) and len(names)<=6,(kind,names,con))
                    fun=re.sub(r"\b[A-Z][A-Z0-9]*\b",lambda m:"v[g.a["+str(names.index(m[0]))+"]]",formula)
                    code=switches.setdefault(fun,1+len(switches))
                    f.write(pack(code,y,*[con[n] for n in names],*([0]*(6-len(names)))))
                    gates+=1
        expected=int(re.search(r"(?m)^CELLS (\d+)",(d/"margin.rpt").read_text())[1])
        need(expected==gates+flops,(expected,gates,flops))
        (p/"functions.inc").write_text('\n'.join(f"case {value}: v[g.y]={code};break;" for code,value in switches.items()))
        sp.run(["g++","-O3","-I",p,"-std=c++17",HERE/"logic.cpp","-o",p/"logic"],check=True)
        data=[field([len(ids),gates+flops,rate,len(checks),doc['ready'],doc['reply']])]
        for k in ['clk','quad','reset_n','bound','stop','request','confirm','code','owner_code','permit','allow_capacity','allow_move','source_quiet','source_bound','saved','offer','write_done']:
            data.append(field([len(inp.get(k,[])),*inp.get(k,[])]))
        for a in out.values():data.append(field([len(a),*a]))
        data.extend(field(row) for row in checks)
        print("loaded",d.name,gates,flops,flush=True)
        a=sp.run([p/"logic"],cwd=p,input='\n'.join(data)+'\n',text=True,capture_output=True,timeout=500)
        if a.returncode:raise ValueError(a.stderr[-600:]+'\n'+str([(q,i) for q,i in ids.items() if "net "+str(i)+" " in a.stderr][:10]))
        res=json.loads(a.stdout)
        res.update(bits=bits,events=rate,comb=gates,ff=flops,cell_functions=len(switches))
        print(res,flush=True)
        (d/"logic.json").write_text(json.dumps(res,indent=2))
if __name__=="__main__":replay(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
