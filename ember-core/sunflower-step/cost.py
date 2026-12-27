"""Whole design structure and module path lengths, using common Yosys passes."""
from sun import prior, sources, suite, need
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


def check(tmp,style):
    bits=33
    structure.sources=lambda folder,online,lanes:sources(style,folder,online)
    result=structure.check(tmp,bits,1)
    prior.sources(bits,tmp/"prior",False,1)
    result["old_path"]=depths(tmp/"prior",bits,True)
    result["new_path"]=depths(tmp/"source",bits,True)
    print("PASS",bits,result["old_path"],result["new_path"],flush=True)
    return result


if __name__=="__main__":
    suite(check)
