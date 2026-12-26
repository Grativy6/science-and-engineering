"""Use Icarus and Yosys. Generate expected vectors from the independent spec."""
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
import json
from verify import reference
from reader import Tag,ASK,RENEW,RETIRE,PAIR,REMOVE

HERE=Path(__file__).resolve().parent


def vectors():
    def vector(op,lamp=0,slot=0,tag=None,auth=1,pause=0):
        y,fire,valid=reference(w,op,lamp,slot,tag,1,pause)
        enc=0 if tag is None else (tag.seat<<11)+(tag.slot<<9)+(tag.epoch<<5)+(tag.lamp<<4)+tag.grant
        return w,1,lamp,op,slot,auth,pause,enc,(y if auth else w),int(fire and auth),int(valid)
    for w in range(65536):
        if not reference(w,REMOVE)[2]:
            yield vector(REMOVE)
            continue
        yield vector(REMOVE)
        for j in range(4):yield vector(PAIR,slot=j)
        for l in (0,1):
            yield vector(RENEW,l)
            yield vector(RETIRE,l)
            digit=(w>>(5*l))&31
            t=Tag(1,(w>>10)&3,w>>12,l,(digit+1)//2)
            yield vector(ASK,l,tag=t)
            if digit&1:
                for wrong in [t._replace(seat=0),t._replace(slot=t.slot%3+1),
                              t._replace(epoch=t.epoch%15+1),t._replace(lamp=1-l),
                              t._replace(grant=t.grant%15+1)]:
                    yield vector(ASK,l,tag=wrong)
                yield vector(ASK,l,tag=t,auth=0)
                yield vector(ASK,l,tag=t,pause=1)


def run(tmp,*cmd):
    r=sp.run(cmd,cwd=tmp,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,timeout=100)
    if r.returncode:raise RuntimeError(r.stdout[-1000:])
    return r.stdout


if __name__=="__main__":
    with TemporaryDirectory(prefix="juniper-") as td:
        tmp=Path(td)
        for f in ("seat_reader.sv","bench.sv","cuts.sv"):
            (tmp/f).write_bytes((HERE/f).read_bytes())
        print(run(tmp,"iverilog","-V").splitlines()[0],run(tmp,"yosys","-V").strip(),flush=True)
        for target in ("bridge_tb","owner_tb","cuts_tb","rule_tb"):
            run(tmp,"iverilog","-Wall","-g2012","-DBENCH_NVM","-s",target,"-o","sim",
                "seat_reader.sv","bench.sv","cuts.sv")
            if target=="rule_tb":
                with (tmp/"oracle.txt").open("w") as out:
                    for line in vectors():print(*line,file=out)
            print(run(tmp,"vvp","sim").splitlines()[0],flush=True)
        run(tmp,"yosys","-Q","-p","read_verilog -sv seat_reader.sv; hierarchy -check -top single_owner; proc; check -assert")
        for name in ("request_edge","seat_reader"):
            run(tmp,"yosys","-Q","-p","read_verilog -sv seat_reader.sv; synth -top "+name+" -flatten -noabc; check -assert; write_json net.json")
            cells=json.loads((tmp/"net.json").read_text())["modules"][name]["cells"]
            print(name, len(cells),"generic cells, including",sum("DFF" in x["type"] for x in cells.values()),"temporary flip-flops")
