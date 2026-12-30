"""All selector, validity and light patterns against literal pixels."""
from pathlib import Path
import tempfile, subprocess as sp
from study import images, taps, ROOT

def test():
    cards=list(images().values())[:6]
    spots=taps(cards)
    signatures=[sum(int(bits[pos])<<j for j,pos in enumerate(spots)) for bits in cards]
    with tempfile.TemporaryDirectory(prefix='six-spots-') as td:
        out=Path(td)/'dut.vvp'
        sp.run(['iverilog','-g2012','-s','run','-o',out,ROOT/'receipt.sv',ROOT/'check.sv'],check=True)
        lines=sp.check_output(['vvp',out],text=True,timeout=40).splitlines()
    states=set()
    for i,row in enumerate(lines):
        j,k,m,c,flags=row.split()
        j,k,m,c=map(int,(j,k,m,c))
        assert i==j*4096+k*64+m
        options={h for h,s in enumerate(signatures) if s&k==m&k}
        assert c==sum(1<<h for h in options)
        expected=(k==63,not options,j<6 and bool(options) and j not in options,
                  options=={j},j in options and len(options)>1,j>=6)
        assert flags==''.join(str(int(x)) for x in expected),row
        states.add((j,k,m&k))
    assert len(lines)==32768 and len(states)==8*3**6
    print('PASS 32768 pin settings, 5832 distinct observations including invalid labels')
    print('PASS comparison against literal frame samples, missing lights ignored')
if __name__=='__main__':test()
