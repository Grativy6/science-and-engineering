"""Offline source tests. Python 3.11+, Icarus Verilog and vvp. Use --proof for Yosys."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations
import sys,subprocess as sp,shutil,hashlib
from labels import legal,number,assign,count,size
from fold import encode,decode
L=Path(__file__).resolve().parent
O=L/'one-mask' if (L/'one-mask').is_dir() else L.parent/'one-mask'
def output(cmd,d):
    r=sp.run(cmd,cwd=d,text=True,capture_output=True,timeout=135)
    if r.returncode:raise RuntimeError((cmd[0],r.stderr[-300:],r.stdout[-300:]))
    return r.stdout
def digest(s,kind,target):
    lines=[l for l in s.splitlines() if l.startswith(kind)]
    assert hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()==target
def test(proof=False):
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    assert count(128,64,0)==size()
    assert number(assign(3*10**18))==3*10**18
    for i in [0,1,3*10**18,(1<<63)-1]:
        assert decode(encode(i))==i and legal(encode(i))
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        output(['iverilog','-g2012','-s','twins_tb','-o','sim',O/'project.sv',O/'otp_model.sv',L/'reader.sv',L/'twins_tb.sv'],d)
        for tag,test,kind,target in [('otp.hex','tests.txt',('CASE ','LAST ','PASS '),'bc3ed7b76d9ef3da13cc9d6649086920a38217435957b20ec843ed31ec5262f5'),
                        ('fold.hex','fold.txt','CASE ','9980454cce3ed604562c5d37999c173058b2f3821c94a88a5e0e10b1eb016209')]:
            shutil.copyfile(L/tag,d/'otp.hex');shutil.copyfile(L/test,d/'tests.txt')
            s=output(['vvp','sim'],d);digest(s,kind,target)
            print(next(l for l in s.splitlines() if l.startswith('PASS ')))
        output(['iverilog','-g2012','-s','flip_tb','-o','sim',L/'reader.sv',L/'flip_tb.sv'],d)
        tag='445a97d0d3a6b17f81cf009ce4b92776'
        s=output(['vvp','sim','+tag='+tag],d)
        vals=[q for q in s.splitlines() if q.startswith('FLIP ')]
        assert len(vals)==8128
        for (i,j),v in zip(combinations(range(128),2),vals):
            x=int(tag,16)^(1<<i)^(1<<j)
            assert not legal(x) and v==f'FLIP {i} {j} {int(x.bit_count()==64)}0'
        print(next(l for l in s.splitlines() if l.startswith('PASS ')))
        if proof:
            for script,n in [('frame.ys',4),('seam.ys',1)]:
                s=output(['yosys','-Q','-T','-s',script],L)
                assert 'no model found: SUCCESS!' in s and s.count('SAT solving finished - model found:')==n
                print('PASS',script,n,'witnesses')
if __name__=='__main__':test('--proof' in sys.argv)
