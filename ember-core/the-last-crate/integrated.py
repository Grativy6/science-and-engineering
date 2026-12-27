"""Check the single-lane path using the unchanged Shorter Shifts test programs."""
from reader import bind, sys, tempfile, Path, need, json, EARLIER
from importlib import import_module
import subprocess, re

# The older dependency chain has its own edges.py. Bind this lab explicitly.
sys.path.insert(0,str(EARLIER))


def tail_depth(tmp, bits):
    cmd = (f"read_verilog -sv skip.sv; chparam -set BITS {bits} skip; "
           "hierarchy -check -top skip; proc; opt; check -assert; ltp -noff")
    out = subprocess.run(["yosys","-p",cmd],cwd=tmp,stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT,check=True,text=True,timeout=90).stdout
    lengths = re.findall(r"Longest topological path in skip \(length=(\d+)\)",out)
    need(len(lengths)==1 and "loop detected" not in out.lower(),"tail path")
    return int(lengths[0])


def trial(job, tmp, bits, aux=None):
    selected=bind(bits)
    harness=import_module(job)
    need(Path(harness.__file__).resolve()==EARLIER/(job+".py"),"wrong test driver")
    # The paired probes load the factory directly. Give them this build's
    # width on every pass, including after a cached module import.
    if job in ("edges","twins","cost"):
        harness.sources=selected
    if job=="streams":
        r=harness.scan(tmp,bits,1)
        need(r["ticks"][-1]==(132292 if bits==32 else 332309),"tail clock")
    elif job=="boots":
        r=harness.boot(tmp,bits,1)
        need(all(v["armed"]<500000 and v["reply"]<500000 for v in r["trials"]),"strict cap")
    elif job=="edges":
        r=harness.test(tmp,bits,1)
    elif job=="twins":
        r=harness.test(tmp,bits,1,aux)
    elif job=="cost":
        r=harness.measure(tmp,bits,1)
        from reader import prior_sources
        prior_sources(tmp/"previous",False,1)
        r["prior_depth"]=tail_depth(tmp/"previous",bits)
        r["crate_depth"]=tail_depth(tmp/"source",bits)
        print("PASS tail depth",bits,r["prior_depth"],r["crate_depth"],flush=True)
    else:
        raise ValueError(job)
    need(r["bits"]==bits and r["lanes"]==1,"configuration")
    return r


if __name__=="__main__":
    job=sys.argv[1]
    args=sys.argv[2:]
    aux=json.loads(Path(args.pop(0)).read_bytes()) if job=="twins" else None
    with tempfile.TemporaryDirectory(prefix="last-crate-") as d:
        data=[trial(job,Path(d)/str(b),b,aux) for b in (32,33)]
    if args:
        with open(args[0],"x",encoding="utf8") as out:
            json.dump(data,out,indent=1)
