"""Hardware replay with Icarus and Yosys. Run python -B rtl.py."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import json
import subprocess as sp

from verify import expected,grant_spec
from household import LIMIT,record,decode,SERVE,GRANT,REVOKE,REPLACE

HERE=Path(__file__).resolve().parent


def vector(word,mask=0,op=0,target=15,pause=0):
    if word>=LIMIT or (pause and op!=REVOKE):
        return word,mask,op,target,pause,word,0
    c,v,t=decode(word)
    if op==SERVE:
        triple,p=expected(c,v,t,mask)
    else:
        triple,p=grant_spec(c,v,t,op,target),-1
    return word,mask,op,target,pause,record(*triple),0 if p<0 else 1<<p


def policy_cases():
    for i in range(65536):
        yield vector(i,1023)
        if i<LIMIT:
            yield vector(i,((i*173)^((i>>4)*13))&1023)
    for v,t,mask in product(range(2),range(4),range(1024)):
        yield vector(record((1,)*8,v,t),mask)
    for c,v,t,op,ix,pause in product([(1,)*8,(0,)*8,(2,)*8,(0,1,2,0,1,2,1,0)],
                                    (0,1),range(4),range(4),range(16),(0,1)):
        yield vector(record(c,v,t),1023,op,ix,pause)


def cut_cases():
    # Other slots contain independent mixed grants, including those that
    # straddle a byte boundary. Always change the addressed pair.
    for p,op in product(range(10),(SERVE,GRANT,REVOKE)):
        rev=int(p>=8)
        c=[2,1,0,1,2,1,0,2]
        c[p%8]=0 if op==GRANT else 1
        yield vector(record(c,rev,(p+1)%4),1<<p,op,p)
    yield vector(record((1,2,2,0,1,0,2,1),0,3),1023,REPLACE)


def run(tmp,*command):
    result=sp.run(command,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=95)
    if result.returncode: raise RuntimeError(result.stdout[-1300:])
    return result.stdout


def test(tmp,top,mode=None):
    args=[] if mode is None else [f"-P{top}.ATOMIC={mode}"]
    run(tmp,"iverilog","-Wall","-g2012","-DBENCH_NVM","-s",top,
        *args,"-o","sim","house_owner.sv","pecan_house.sv","policy_tb.sv","cuts_tb.sv")
    print(run(tmp,"vvp","sim").strip(),flush=True)


if __name__=="__main__":
    with TemporaryDirectory(prefix="house-owner-") as folder:
        tmp=Path(folder)
        for f in ("house_owner.sv","pecan_house.sv","policy_tb.sv","cuts_tb.sv"):
            (tmp/f).write_bytes((HERE/f).read_bytes())
        with (tmp/"reference.txt").open("w") as output:
            for line in policy_cases(): print(*line,file=output)
        with (tmp/"cuts.txt").open("w") as output:
            for x,p,o,t,_,y,k in cut_cases():
                if x==y:raise ArithmeticError("expected a change")
                print(x,p,o,t,y,k,file=output)
        print(run(tmp,"iverilog","-V").splitlines()[0],run(tmp,"yosys","-V").strip(),flush=True)
        test(tmp,"policy_tb")
        for mode in (1,0):
            test(tmp,"race_tb",mode)
            test(tmp,"cuts_tb",mode)
            run(tmp,"yosys","-Q","-p",f"read_verilog -sv house_owner.sv pecan_house.sv; chparam -set ATOMIC {mode} pecan_house; hierarchy -check -top pecan_house; proc; check -assert")
            run(tmp,"yosys","-Q","-p",f"read_verilog -sv house_owner.sv; chparam -set ATOMIC {mode} house_owner; synth -top house_owner -flatten -noabc; check -assert; write_json net.json")
            net=json.loads((tmp/"net.json").read_text())["modules"]["house_owner"]["cells"]
            print("Generic controller cells",len(net),"including flip-flops",
                  sum("DFF" in s["type"] for s in net.values()),flush=True)
