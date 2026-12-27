"""Whole design structure and module path lengths, using common Yosys passes."""
from assemble_list import pack, sources, Path, old, sys, json, need, tempfile
import structure, subprocess, re


def depths(folder,bits,new):
    out={}
    for unit,top in (("prefix","front"),("windows","windows"),("skip","skip"),("phase","recover" if new else "phase_expand")):
        script=(f"read_verilog -sv {unit}.sv; chparam -set BITS {bits} {top}; hierarchy -check -top {top}; "
                "proc; flatten; opt; check -assert; ltp -noff")
        log=subprocess.run(["yosys","-p",script],cwd=folder,stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,check=True,text=True,timeout=100).stdout
        lengths=re.findall(r"Longest topological path in \S+ \(length=(\d+)\)",log)
        need(len(lengths)==1 and "loop detected" not in log.lower(),top+" path")
        out[unit]=int(lengths[0])
    return out


def check(tmp,bits):
    structure.sources=lambda folder,online,lanes:sources(bits,folder,online,lanes)
    result=structure.check(tmp,bits,1)
    pack.sources(bits,tmp/"prior",False,1)
    result["old_path"]=depths(tmp/"prior",bits,True)
    result["new_path"]=depths(tmp/"source",bits,True)
    print("PASS",bits,result["old_path"],result["new_path"],flush=True)
    return result


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="list-net-") as d:
        data=[check(Path(d)/str(bits),bits) for bits in (32,33)]
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
