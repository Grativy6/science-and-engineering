"""Compile and test both one_journal configurations. Requires Icarus and Yosys."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
from collections import Counter
import json
import subprocess as sp
from verify import expected
from journal import HERE,Command,ORDER,transitions,enrollment,rom,need


def vectors():
    # Full two-lane race matrix for each head/status. Single-port operations,
    # adoption collisions, grant collisions and STOP collisions are extra.
    for code in range(27):
        i=code//3
        for left,right in product(range(-1,9),repeat=2):
            yield code,Command(left=left,right=right)
        for target in range(9):
            yield code,Command(advance=target)
            yield code,Command(grant=target)
            yield code,Command(advance=target,grant=i,left=i,right=i)
            yield code,Command(stop=True,advance=target,grant=i,left=i,right=i)
        yield code,Command(grant=i,left=i,right=i)
        yield code,Command(stop=True,left=i,right=i)
        yield code,Command()


def inputs(tmp):
    ids,_=enrollment()
    need((HERE/"roster.svh").read_text(encoding="ascii")==rom(ids),"stale ROM")
    (tmp/"ids.mem").write_text("".join(f"{x:064x}\n" for x in ids+[0]))
    with (tmp/"policy.txt").open("w") as output:
        for code,cmd in vectors():
            state=expected(code,cmd)
            target,lane=(code,0) if state is None else (3*ORDER.index(state[0])+state[1],state[2])
            print(code,int(cmd.stop),*(9 if i<0 else i for i in cmd[1:]),target,lane,file=output)
    with (tmp/"change.txt").open("w") as output:
        for d in transitions():
            print(d.old,d.new,d.winner,("adopt","grant","claim","retire").index(d.kind),file=output)


def run(tmp,*args):
    result=sp.run(args,cwd=tmp,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=95)
    if result.returncode: raise RuntimeError(result.stdout[-1100:])
    return result.stdout


if __name__=="__main__":
    with TemporaryDirectory(prefix="blink-nvm-") as folder:
        tmp=Path(folder)
        inputs(tmp)
        print(run(tmp,"iverilog","-V").splitlines()[0],run(tmp,"yosys","-V").strip(),flush=True)
        for file in ("one_journal.sv","roster.svh","journal_tb.sv","pecan_owner.sv","owner_tb.sv"):
            (tmp/file).write_bytes((HERE/file).read_bytes())
        for mode in (1,0):
            run(tmp,"iverilog","-g2012","-Wall","-DBENCH_NVM","-s","owner_tb",
                f"-Powner_tb.ATOMIC={mode}","-o","sim","one_journal.sv","pecan_owner.sv","owner_tb.sv")
            print("\n".join(line for line in run(tmp,"vvp","sim").splitlines() if line.startswith("PASS")),flush=True)
            run(tmp,"yosys","-Q","-p",f"read_verilog -sv one_journal.sv pecan_owner.sv; chparam -set ATOMIC {mode} pecan_owner; hierarchy -check -top pecan_owner; proc; check -assert")
        for mode,slots in product((1,0),(1,0)):
            run(tmp,"iverilog","-g2012","-Wall","-s","journal_tb",
                f"-Pjournal_tb.ATOMIC={mode}",f"-Pjournal_tb.LOCAL_SLOTS={slots}","-o","sim","one_journal.sv","journal_tb.sv")
            print(run(tmp,"vvp","sim").splitlines()[0],flush=True)
            run(tmp,"yosys","-Q","-p",f"read_verilog -sv one_journal.sv; chparam -set ATOMIC {mode} -set LOCAL_SLOTS {slots} one_journal; synth -top one_journal -flatten -noabc; check -assert; write_json design.json")
            cells=json.loads((tmp/"design.json").read_text())["modules"]["one_journal"]["cells"]
            types=Counter(x["type"] for x in cells.values())
            print("Generic cells",len(cells),"including temporary flip-flops",sum(n for t,n in types.items() if "DFF" in t),flush=True)
