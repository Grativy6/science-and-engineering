"""Test the synthesizable observer against literal frames and boundary cases."""
from rotation import *
from pathlib import Path
import subprocess as sp, tempfile

def vectors(frames):
    for row in range(128):
        # Every row, both fixed outcomes. 6 is outside the promised six.
        yield (row,3,3,3,3,SIZE,SIZE,-1,-1,-1)
        yield (row,3,6,6,6,SIZE,SIZE,-1,-1,-1)
    for row in [0,55,78]:
        for a,b,t,lo,hi in windows(differences(frames[:6]),row*192):
            for k in sorted({1,lo-1,lo,hi,hi+1,SIZE-1}):
                if 0<k<SIZE:yield (row,t,a,b,b,k,SIZE,-1,-1,-1)
        for tick in [0,12000,SIZE-1]:
            yield (row,3,3,3,3,SIZE,SIZE,tick,-1,-1)
            yield (row,3,3,3,3,SIZE,SIZE,-1,tick,-1)
            yield (row,3,3,3,3,SIZE,SIZE,-1,-1,tick)
        yield (row,3,3,3,3,SIZE,SIZE,15,-1,1)
    # A phantom, a rotated rejection, a two-switch phantom and an early departure.
    l=SIZE-78*192
    yield (0,3,2,1,1,12000,SIZE,-1,-1,-1)
    yield (78,3,2,1,1,12000,SIZE,-1,-1,-1)
    yield (78,3,1,2,1,l,l+12000,-1,-1,-1)
    yield (78,3,3,2,2,SIZE-1,SIZE,-1,-1,-1)

def main():
    frames=list(images().values())
    data=frames[:]
    expected=[]
    for v in vectors(frames):
        row,t,a,b,c,p,q,miss,cancel,flip=v
        x,y,z,g=[cycle(frames[j],192*row) for j in (a,b,c,t)]
        word=x[:p]+y[p:q]+z[q:]
        if flip>=0:word=word[:flip]+str(1-int(word[flip]))+word[flip+1:]
        if miss>=0:word=word[:miss]+g[miss]+word[miss+1:]
        if cancel>=0:word,g=word[:cancel],g[:cancel]
        ok=word==g and miss<0 and cancel<0
        expected.append(int(ok))
        data.append(' '.join(map(str,(*v,int(ok),int(word!=g)))))
    assert expected[-4:]==[1,0,1,1]
    with tempfile.TemporaryDirectory(prefix='scan-') as td:
        obj=Path(td)/'obj'
        c=sp.run(['verilator','--cc','--exe','--build','-j','2','-O3','--top-module','scan',
                  '--Mdir',obj,ROOT/'scan.sv',ROOT/'scan.cpp'],cwd=td,timeout=200,capture_output=True,text=True)
        if c.returncode:raise RuntimeError((c.stdout+c.stderr)[-800:])
        result=sp.check_output([obj/'Vscan'],cwd=td,input='\n'.join(data)+'\n',text=True,timeout=100)
        assert result.startswith(f'PASS {len(expected)} scans,')
        print(result.strip())
    print('PASS ordinary splice, rotated rejection, two changes, late departure:',expected[-4:])
if __name__=='__main__':main()
