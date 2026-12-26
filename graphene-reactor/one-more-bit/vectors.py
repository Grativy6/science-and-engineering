"""Independent floating-point controls for the integer decoder, piped to C."""
import math
from pathlib import Path
import subprocess
import tempfile
from itertools import product

cwd = Path(__file__).resolve().parent
N = 1 << 23


def response(t, lag, s):
    def unit(start):
        return -math.expm1(-5*max(0,t-lag-start))
    return s*(unit(0)-unit(.35))+(2-2*s)*(unit(.0875)-unit(.2625))


def cases():
    for i in range(33):
        T = .1438844+i*.0000042/32
        for lag in [k*.08/160 for k in range(161)]+[
                T-.0875,2*T-.2625,.07883623,.07883626462]:
            for s, expected in [(.8,1),(1.2,0)]:
                x = response(T,lag,s)
                y = response(2*T,lag,s)
                for d1,d2 in product([-.053,0,.053],repeat=2):
                    yield round(N*(x+d1)), round(N*(y+d2)), expected
    yield N,0,-1
    yield 0,N,-1
    yield 0xffffffff,0xffffffff,-1


with tempfile.TemporaryDirectory() as tmp:
    binary = Path(tmp)/"smoke"
    subprocess.run(["cc","-std=c11","-O2","-Wall","-Wextra","-Werror",
                    str(cwd/"decoder_smoke.c"),"-o",str(binary)],check=True)
    values=list(cases())
    if len(values) != 33*165*2*9+3:
        raise ArithmeticError("vector coverage")
    subprocess.run([str(binary)],input="".join("%d %d %d\n"%v for v in values),text=True,check=True)
