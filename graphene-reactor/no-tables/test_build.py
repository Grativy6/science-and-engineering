"""Run with python3 -B test_build.py on Linux. No target hardware, no downloads."""
from pathlib import Path
from itertools import product
import csv,math,subprocess as sp,sys,tempfile

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/"between-ticks"),str(here.parent/"one-clock")]
from check_arithmetic import rows21,rows31
from check_reachable import TABLE


def inputs():
    with (here.parent/"between-ticks/conflicts.csv").open() as f:
        for row in csv.DictReader(f):
            for name in ("M","E"):
                yield int(row[name+"_first"]),int(row["common_second"]),int(name=="M")
    def y(t,d,s):
        def step(b):
            return -math.expm1(-5*max(0,t-d-b))
        return s*(step(0)-step(.35))+(2-2*s)*(step(.0875)-step(.2625))
    for i in range(9):
        T=.1438844+.0000042*i/8
        for d in [k*.001 for k in range(81)]+[T-.0875,2*T-.2625,.078836241]:
            for s in [.8,1.2]:
                for n,m in product([-.053,0,.053],repeat=2):
                    yield round((y(T,d,s)+n)*4194304),round((y(2*T,d,s)+m)*8388608),int(s==.8)


def run(*args):
    return sp.check_output(args,encoding="utf8",timeout=20).strip()


print(run("cc","--version").splitlines()[0],run("cc","-dumpmachine"))
with tempfile.TemporaryDirectory(prefix="clock-") as folder:
    exe=Path(folder)/"check"
    obj=Path(folder)/"encoder.o"
    args=["cc","-Wall","-Wextra","-Werror","-std=c11"]
    for opt in ("-Os","-O2"):
        for method,rows in ((0,TABLE),(21,list(rows21())),(31,list(rows31()))):
            run(*args,opt,"-DMETHOD="+str(method),"-c",here/"entry.c","-o",obj)
            sections={line.split()[0]:int(line.split()[1]) for line in run("size","-A",obj).splitlines()
                      if line.startswith(".")}
            print(opt,method, {k:v for k,v in sections.items() if k.startswith((".text",".rodata",".bss",".data"))},flush=True)
            symbols=run("nm","-S",obj).splitlines()
            asm=run("objdump","-dr","--no-show-raw-insn",obj)
            if "--asm" in sys.argv:
                print(asm,flush=True)
            if method:
                if any(v and not k.startswith((".text",".comment",".note",".eh_frame")) for k,v in sections.items()):
                    raise ArithmeticError("inspect extra data section")
                if run("nm","-u",obj):
                    raise ArithmeticError("unexpected external helper")
                if not symbols or any(len(line.split())!=4 or line.split()[2].upper()!="T"
                                      for line in symbols):
                    raise ArithmeticError("unexpected symbol")
                if any((("jmp" in line or "call" in line) and "*" in line) or "%rip" in line
                       for line in asm.splitlines()):
                    raise ArithmeticError("inspect indirection")
            else:
                print("  Fixed constants:",[(row.split()[-1],int(row.split()[1],16))
                       for row in symbols if row.split()[2].upper()=="R"],flush=True)
            run(*args,"-Os",obj,here/"driver.c","-o",exe)
            with sp.Popen([str(exe)],stdin=sp.PIPE,text=True) as test:
                print(len(rows),file=test.stdin)
                for pair in rows:print(*pair,file=test.stdin)
                for v in inputs():print(*v,file=test.stdin)
                test.stdin.close()
                if test.wait(timeout=15):
                    raise ArithmeticError("C check")
